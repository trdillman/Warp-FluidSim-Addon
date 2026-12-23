"""Zero-copy GPU shaded mesh renderer for live SURFACE mode playback.

Draws the Marching Cubes surface extracted on the GPU directly inside
``POST_VIEW`` via an interleaved ``(pos, normal)`` RGBA32F ``GPUTexture``
(CUDA-OpenGL on Windows OpenGL, ``SDKTransport`` on Windows Blender 5.3+
Vulkan). On Pause, Scrub, Mode Switch, or Render, Output Publication clears
this overlay and materializes the real Blender ``Mesh`` datablock.
"""

from __future__ import annotations

from dataclasses import dataclass
import os

import numpy as np

from . import gpu_source

SURFACE_GPU_PLAYBACK_ENV = "FLUIDSIM_SURFACE_GPU_PLAYBACK"


def surface_gpu_playback_enabled(gpu_module=None) -> bool:
    """True when zero-copy GPU shaded surface playback is allowed.

    On Windows Vulkan, ``SDKTransport`` is a fixed-capacity particle transport
    whose capacity growth tears down and recreates Vulkan external memory
    (~2.5 s stall per power-of-two triangle-count doubling). Surface mode on
    Vulkan therefore uses the direct ``SparseMCExtractor`` + ``_swap_mesh``
    real Blender Mesh path by default unless ``FLUIDSIM_SURFACE_GPU_PLAYBACK=force``.
    """
    env = os.environ.get(SURFACE_GPU_PLAYBACK_ENV, "1").strip().lower()
    if env in {"0", "off", "false", "no"}:
        return False
    if not gpu_source.available(gpu_module):
        return False
    if gpu_source.backend_type(gpu_module) == "VULKAN" and env != "force":
        return False
    return True


@dataclass(frozen=True)
class PublishedSurfaceMesh:
    """Immutable GPU surface snapshot handed from Output Publication to draw."""

    frame_id: int
    scene_key: int | None
    device_mesh: object
    n_verts: int
    n_tris: int
    n_corners: int
    absorption: tuple[float, float, float] = (0.25, 0.6, 0.75)


_SURFACE_VERT = """
void main()
{
  int w = textureSize(surface_tex, 0).x;
  int p_idx = pidx * 2;
  int n_idx = p_idx + 1;
  vec3 pos = texelFetch(surface_tex, ivec2(p_idx % w, p_idx / w), 0).xyz;
  vec3 norm = texelFetch(surface_tex, ivec2(n_idx % w, n_idx / w), 0).xyz;
  v_world_pos = pos;
  v_world_normal = norm;
  gl_Position = u_view_proj * vec4(pos, 1.0);
}
"""

_SURFACE_FRAG = """
void main()
{
  vec3 N = normalize(v_world_normal);
  if (!gl_FrontFacing) {
    N = -N;
  }
  vec3 V = normalize(u_cam_pos.xyz - v_world_pos);
  float ndotv = clamp(dot(N, V), 0.0, 1.0);

  // Key and rim studio lights in world space (Z-up)
  vec3 L_key = normalize(vec3(0.45, -0.55, 0.70));
  vec3 L_rim = normalize(vec3(-0.60, 0.50, 0.62));
  vec3 H_key = normalize(L_key + V);
  vec3 H_rim = normalize(L_rim + V);

  // Schlick Fresnel for water (F0 = 0.02)
  float fresnel = 0.02 + 0.98 * pow(1.0 - ndotv, 5.0);

  // Sky / ground reflection gradient
  vec3 R = reflect(-V, N);
  float sky_t = clamp(R.z * 0.5 + 0.5, 0.0, 1.0);
  vec3 ground_col = vec3(0.10, 0.14, 0.18);
  vec3 horizon_col = vec3(0.55, 0.68, 0.78);
  vec3 zenith_col = vec3(0.82, 0.91, 0.98);
  vec3 env_col = mix(ground_col, mix(horizon_col, zenith_col, pow(sky_t, 0.7)), smoothstep(0.0, 0.55, sky_t));

  // Deep water body + subtle subsurface wrap
  float diff = clamp(dot(N, L_key) * 0.5 + 0.5, 0.0, 1.0);
  vec3 deep_col = u_tint.rgb * (0.28 + 0.55 * diff);
  vec3 shallow_col = mix(u_tint.rgb, vec3(0.75, 0.92, 0.97), 0.35);
  vec3 body_col = mix(deep_col, shallow_col, pow(1.0 - ndotv, 2.0) * 0.45);

  // Crisp specular highlights
  float spec_key = pow(max(dot(N, H_key), 0.0), 140.0) * 1.15;
  float spec_rim = pow(max(dot(N, H_rim), 0.0), 48.0) * 0.35;

  vec3 color = mix(body_col, env_col, clamp(fresnel * 1.15, 0.0, 0.92));
  color += vec3(1.0, 0.99, 0.97) * (spec_key + spec_rim);

  // Subtle gamma-safe tone curve for Blender's viewport framebuffer
  color = color / (color + vec3(0.65));
  frag = vec4(color, 1.0);
}
"""


def _build_surface_shader(gpu):
    info = gpu.types.GPUShaderCreateInfo()
    info.vertex_in(0, "INT", "pidx")
    iface = gpu.types.GPUStageInterfaceInfo("fluidsim_surface_gpu_iface")
    iface.smooth("VEC3", "v_world_pos")
    iface.smooth("VEC3", "v_world_normal")
    info.vertex_out(iface)
    info.fragment_out(0, "VEC4", "frag")
    info.push_constant("MAT4", "u_view_proj")
    info.push_constant("VEC4", "u_cam_pos")
    info.push_constant("VEC4", "u_tint")
    info.sampler(0, "FLOAT_2D", "surface_tex")
    info.vertex_source(_SURFACE_VERT)
    info.fragment_source(_SURFACE_FRAG)
    return gpu.shader.create_from_info(info)


class SurfaceGPURenderer:
    """Renders GPU-resident Marching Cubes triangles in ``POST_VIEW``."""

    def __init__(self):
        self._shader = None
        self._texture_bridge = None
        self._surface_tex = None
        self._index_batch = None
        self._index_capacity = 0
        self._frame_id = None
        self.gpu_uploads = 0
        self.draws = 0

    def _ensure_index_batch(self, gpu, n_corners: int):
        if self._index_batch is not None and self._index_capacity >= n_corners:
            return
        cap = max(int(n_corners), 4096)
        cap = 1 << (cap - 1).bit_length()
        fmt = gpu.types.GPUVertFormat()
        fmt.attr_add(id="pidx", comp_type="I32", len=1, fetch_mode="INT")
        vbo = gpu.types.GPUVertBuf(fmt, cap)
        vbo.attr_fill("pidx", np.arange(cap, dtype=np.int32))
        self._index_batch = gpu.types.GPUBatch(type="TRIS", buf=vbo)
        self._index_capacity = cap

    def _upload(self, gpu, record: PublishedSurfaceMesh) -> bool:
        if not surface_gpu_playback_enabled(gpu):
            return False
        if record.n_corners <= 0 or record.device_mesh is None:
            self._surface_tex = None
            self._frame_id = record.frame_id
            return False
        try:
            if self._shader is None:
                self._shader = _build_surface_shader(gpu)
            if self._texture_bridge is None:
                if gpu_source.backend_type(gpu) == "VULKAN":
                    self._texture_bridge = gpu_source.shared_vulkan_texture()
                else:
                    self._texture_bridge = gpu_source.PositionTexture()
            self._surface_tex = self._texture_bridge.upload(gpu, record.device_mesh)
            self._ensure_index_batch(gpu, record.n_corners)
            self._frame_id = record.frame_id
            self.gpu_uploads += 1
            return True
        except Exception as exc:  # noqa: BLE001 - fall back to real Blender Mesh
            gpu_source.disable(f"GPU surface playback failed: {exc}")
            self.free()
            return False

    def draw(self, record: PublishedSurfaceMesh, *, view_matrix, projection_matrix) -> bool:
        import gpu

        if record is None or record.n_corners <= 0:
            return False
        if record.frame_id != self._frame_id or self._surface_tex is None:
            if not self._upload(gpu, record):
                return False
        if self._shader is None or self._surface_tex is None or self._index_batch is None:
            return False

        view_proj = projection_matrix @ view_matrix
        view = np.asarray(view_matrix, dtype=np.float32).reshape(4, 4)
        inv_view = np.linalg.inv(view.astype(np.float64))
        cam_pos = (
            float(inv_view[0, 3]),
            float(inv_view[1, 3]),
            float(inv_view[2, 3]),
            1.0,
        )
        tint = (
            float(record.absorption[0]),
            float(record.absorption[1]),
            float(record.absorption[2]),
            1.0,
        )

        state = gpu.state
        saved_blend = state.blend_get()
        saved_depth = state.depth_test_get()
        saved_mask = state.depth_mask_get()
        try:
            state.blend_set("NONE")
            state.depth_test_set("LESS_EQUAL")
            state.depth_mask_set(True)
            state.face_culling_set("NONE")

            self._shader.bind()
            self._shader.uniform_float("u_view_proj", view_proj)
            self._shader.uniform_float("u_cam_pos", cam_pos)
            self._shader.uniform_float("u_tint", tint)
            self._shader.uniform_sampler("surface_tex", self._surface_tex)
            self._index_batch.draw_range(
                self._shader, elem_start=0, elem_count=int(record.n_corners))
            self.draws += 1
            return True
        finally:
            state.blend_set(saved_blend)
            state.depth_test_set(saved_depth)
            state.depth_mask_set(saved_mask)
            state.face_culling_set("NONE")

    def free(self) -> None:
        bridge = self._texture_bridge
        self._texture_bridge = None
        self._surface_tex = None
        self._index_batch = None
        self._index_capacity = 0
        self._shader = None
        self._frame_id = None
        if bridge is not None:
            try:
                if bridge is gpu_source._SHARED_VULKAN:
                    gpu_source.free_shared_vulkan_texture()
                else:
                    bridge.free()
            except Exception:  # noqa: BLE001 - teardown must not raise
                pass
