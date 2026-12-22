"""Zero-host-copy particle positions for Liquid Preview (CUDA -> OpenGL).

Publication can hand Liquid Preview an owned device snapshot of the particle
positions (:class:`~..sim.frame_output.DevicePoints`) instead of a NumPy copy.
This module copies that snapshot straight into a Blender ``GPUTexture`` with
CUDA-OpenGL interop: the texture is registered with CUDA once, and every new
frame is one map / device-to-array copy / unmap on the Warp stream, issued from
the draw callback where Blender's GL context is current. The sprite shaders
then fetch positions from the texture instead of a vertex buffer.

Only the OpenGL backend on Windows with an NVIDIA driver is supported. Any
failure disables the path for the session and the preview falls back to the
CPU upload, so the worst case is the old behaviour.
"""

from __future__ import annotations

import ctypes
import os
import sys

ROW_WIDTH = 2048

_GL_FRAMEBUFFER = 0x8D40
_GL_COLOR_ATTACHMENT0 = 0x8CE0
_GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME = 0x8CD1
_GL_TEXTURE_2D = 0x0DE1
_CU_GRAPHICS_REGISTER_FLAGS_WRITE_DISCARD = 2
_CU_MEMORYTYPE_DEVICE = 2
_CU_MEMORYTYPE_ARRAY = 3

_STATE: dict[str, str | None] = {"disabled_reason": None}
# Keep the CUDA handle and its GL owners alive when retirement cannot be proved.
# Add-on disable and redraw handler replacement must not release those owners.
_QUARANTINED = set()


class _CudaMemcpy2D(ctypes.Structure):
    _fields_ = [
        ("srcXInBytes", ctypes.c_size_t), ("srcY", ctypes.c_size_t),
        ("srcMemoryType", ctypes.c_int), ("srcHost", ctypes.c_void_p),
        ("srcDevice", ctypes.c_uint64), ("srcArray", ctypes.c_void_p),
        ("srcPitch", ctypes.c_size_t),
        ("dstXInBytes", ctypes.c_size_t), ("dstY", ctypes.c_size_t),
        ("dstMemoryType", ctypes.c_int), ("dstHost", ctypes.c_void_p),
        ("dstDevice", ctypes.c_uint64), ("dstArray", ctypes.c_void_p),
        ("dstPitch", ctypes.c_size_t),
        ("WidthInBytes", ctypes.c_size_t), ("Height", ctypes.c_size_t),
    ]


def disable(reason):
    """Turn the GPU path off for this session (first reason wins)."""
    if _STATE["disabled_reason"] is None:
        _STATE["disabled_reason"] = str(reason)
        print(f"FluidSim: Liquid Preview GPU path off, using CPU upload ({reason})")


def disabled_reason():
    return _STATE["disabled_reason"]


def reset():
    """Re-enable after a disable (tests, add-on reload)."""
    _STATE["disabled_reason"] = None


def available(gpu_module=None):
    """True when publication may hand the preview device-only positions."""
    if _QUARANTINED or _STATE["disabled_reason"] is not None:
        return False
    if os.environ.get("FLUIDSIM_PREVIEW_GPU", "1").strip() in {"0", "off", "false"}:
        return False
    return _platform_ok(gpu_module)


def _platform_ok(gpu_module=None):
    """Windows, Blender's OpenGL backend: where CUDA-GL interop applies."""
    if sys.platform != "win32":
        return False
    try:
        if gpu_module is None:
            import gpu as gpu_module
        if gpu_module.platform.backend_type_get() != "OPENGL":
            return False
    except Exception:  # noqa: BLE001 - background mode or no GPU module
        return False
    return True


def _check(code, what):
    if code != 0:
        raise RuntimeError(f"{what} failed (CUDA error {code})")


def _gl_proc(name, restype, *argtypes):
    gl = ctypes.WinDLL("opengl32")
    gl.wglGetProcAddress.restype = ctypes.c_void_p
    gl.wglGetProcAddress.argtypes = [ctypes.c_char_p]
    address = gl.wglGetProcAddress(name.encode())
    if not address:
        raise RuntimeError(f"OpenGL entry point {name} not found")
    return ctypes.WINFUNCTYPE(restype, *argtypes)(address)


class _CudaContext:
    """Push the Warp device's CUDA context for the duration of a block."""

    def __init__(self, owner, context):
        self._owner = owner
        self._cuda = owner._cuda
        self._context = context

    def __enter__(self):
        _check(self._cuda.cuCtxPushCurrent_v2(ctypes.c_void_p(self._context)),
               "cuCtxPushCurrent")
        return self

    def __exit__(self, _kind, exc, _traceback):
        previous = ctypes.c_void_p()
        try:
            _check(self._cuda.cuCtxPopCurrent_v2(ctypes.byref(previous)), "cuCtxPopCurrent")
            if previous.value != self._context:
                raise RuntimeError("cuCtxPopCurrent restored an unexpected CUDA context")
        except Exception as error:
            self._owner._restore_error = error
            self._owner.quarantine(error)
            if exc is None:
                raise
            exc.add_note(str(error))
        return False


class PositionTexture:
    """An RGBA32F texture of particle positions, fed from CUDA memory."""

    def __init__(self):
        self.texture = None
        self._framebuffer = None
        self._resource = None
        self._context = None
        self._size = (0, 0)
        self._cuda = None
        self._mapped_stream = None
        self._restore_error = None
        self.copies = 0

    @property
    def size(self):
        return self._size

    def _ensure(self, gpu, width, rows, context):
        if (self.texture is not None and self._size[0] == width
                and self._size[1] >= rows and self._context == context):
            return
        self.free()
        if self._cuda is None:
            self._cuda = ctypes.WinDLL("nvcuda")
        # Grow in steps so a rising particle count does not re-register often.
        height = max(rows, 1)
        height = 1 << (height - 1).bit_length()
        texture = gpu.types.GPUTexture((width, height), format="RGBA32F")
        framebuffer = gpu.types.GPUFrameBuffer(color_slots=texture)
        get_attachment = _gl_proc(
            "glGetFramebufferAttachmentParameteriv", None, ctypes.c_uint,
            ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_int))
        name = ctypes.c_int(0)
        with framebuffer.bind():
            get_attachment(_GL_FRAMEBUFFER, _GL_COLOR_ATTACHMENT0,
                           _GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME,
                           ctypes.byref(name))
        if not name.value:
            raise RuntimeError("could not read the OpenGL texture name")
        resource = ctypes.c_void_p()
        with _CudaContext(self, context):
            result = self._cuda.cuGraphicsGLRegisterImage(
                ctypes.byref(resource), ctypes.c_uint(name.value),
                ctypes.c_uint(_GL_TEXTURE_2D),
                ctypes.c_uint(_CU_GRAPHICS_REGISTER_FLAGS_WRITE_DISCARD))
            # Preserve any acquired handle before status or context exit can fail.
            if resource.value:
                self.texture, self._framebuffer = texture, framebuffer
                self._resource, self._context = resource, context
                self._size = (width, height)
            _check(result, "cuGraphicsGLRegisterImage")
            if not resource.value:
                raise RuntimeError("CUDA registered the preview texture without returning a handle")

    def upload(self, gpu, points):
        """Copy a :class:`DevicePoints` snapshot into the texture (GPU only)."""
        import warp as wp

        array = points.array
        device = array.device
        if not getattr(device, "is_cuda", False):
            raise RuntimeError("positions are not on a CUDA device")
        width, rows = int(points.row_width), int(points.rows)
        if int(array.shape[0]) < width * rows:
            raise RuntimeError("device snapshot is smaller than its rows")
        if self in _QUARANTINED or self._mapped_stream is not None:
            raise RuntimeError("CUDA preview texture must be retired before reuse")
        self._ensure(gpu, width, rows, device.context)
        cuda = self._cuda
        stream = ctypes.c_void_p(wp.get_stream(device).cuda_stream)
        with _CudaContext(self, self._context):
            # A driver error can report earlier work, so a failed map leaves
            # ownership uncertain until an unmap and retirement are checked.
            self._mapped_stream = stream
            _check(cuda.cuGraphicsMapResources(
                1, ctypes.byref(self._resource), stream), "cuGraphicsMapResources")
            try:
                mapped = ctypes.c_void_p()
                _check(cuda.cuGraphicsSubResourceGetMappedArray(
                    ctypes.byref(mapped), self._resource, 0, 0),
                    "cuGraphicsSubResourceGetMappedArray")
                params = _CudaMemcpy2D()
                params.srcMemoryType = _CU_MEMORYTYPE_DEVICE
                params.srcDevice = int(array.ptr)
                params.srcPitch = width * 16
                params.dstMemoryType = _CU_MEMORYTYPE_ARRAY
                params.dstArray = mapped
                params.WidthInBytes = width * 16
                params.Height = rows
                _check(cuda.cuMemcpy2DAsync_v2(ctypes.byref(params), stream),
                       "cuMemcpy2DAsync")
            except Exception as error:
                try:
                    self._unmap()
                except Exception as unmap_error:
                    error.add_note(str(unmap_error))
                raise
            else:
                self._unmap()
        self.copies += 1
        return self.texture

    def _unmap(self):
        # Unmap orders any submitted copy before subsequent GL use or release.
        _check(self._cuda.cuGraphicsUnmapResources(
            1, ctypes.byref(self._resource), self._mapped_stream),
            "cuGraphicsUnmapResources")
        self._mapped_stream = None

    def quarantine(self, error):
        _QUARANTINED.add(self)
        disable(error)

    def free(self):
        if self._restore_error is not None:
            raise RuntimeError("CUDA context restoration is uncertain") from self._restore_error
        try:
            if self._resource is not None:
                with _CudaContext(self, self._context):
                    if self._mapped_stream is not None:
                        self._unmap()
                    _check(self._cuda.cuGraphicsUnregisterResource(self._resource),
                           "cuGraphicsUnregisterResource")
        except Exception as error:
            self.quarantine(error)
            raise
        self._resource = None
        self._context = None
        self.texture = self._framebuffer = None
        self._size = (0, 0)
        _QUARANTINED.discard(self)
