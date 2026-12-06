from contextlib import nullcontext
import ctypes
import sys
from types import SimpleNamespace

import pytest

from fluidSim_warp_blender51.blender.liquid_preview import gpu_source, passes


class Driver:
    def __init__(self):
        self.errors = {}
        self.calls = []
        self.handles = set()

    def __getattr__(self, name):
        def call(*args):
            self.calls.append(name)
            if name in self.errors:
                return self.errors[name]
            if name == 'cuCtxPopCurrent_v2':
                args[0]._obj.value = 42
            elif name == 'cuGraphicsGLRegisterImage':
                args[0]._obj.value = 10
                self.handles.add(10)
            elif name == 'cuGraphicsUnregisterResource':
                self.handles.remove(args[0].value)
            return 0
        return call


@pytest.fixture
def interop(monkeypatch):
    driver = Driver()
    gpu_source.reset()
    monkeypatch.setattr(gpu_source, '_QUARANTINED', set())
    monkeypatch.setattr(gpu_source, '_platform_ok', lambda _: True)
    monkeypatch.setattr(ctypes, 'WinDLL', lambda _: driver, raising=False)
    monkeypatch.setattr(gpu_source, '_gl_proc', lambda *_: lambda *args: setattr(args[-1]._obj, 'value', 7))
    monkeypatch.setitem(sys.modules, 'warp', SimpleNamespace(
        get_stream=lambda _: SimpleNamespace(cuda_stream=0)))
    gpu = SimpleNamespace(types=SimpleNamespace(
        GPUTexture=lambda *args, **kwargs: object(),
        GPUFrameBuffer=lambda **kwargs: SimpleNamespace(bind=nullcontext)))
    array = SimpleNamespace(device=SimpleNamespace(is_cuda=True, context=42),
                            shape=(12,), ptr=24)
    points = SimpleNamespace(array=array, row_width=3, rows=2)
    yield driver, gpu, points
    gpu_source.reset()


@pytest.mark.parametrize('failure', ['cuGraphicsUnregisterResource', 'cuCtxPushCurrent_v2'])
def test_failed_retirement_keeps_owners_and_can_retry(interop, failure):
    driver, gpu, points = interop
    texture = gpu_source.PositionTexture()
    owner = texture.upload(gpu, points)
    driver.errors[failure] = 999
    with pytest.raises(RuntimeError, match='CUDA error 999'):
        texture.free()
    assert texture.texture is owner and texture._framebuffer is not None
    assert texture._resource.value == 10 and texture._context == 42
    assert texture in gpu_source._QUARANTINED and not gpu_source.available(gpu)
    gpu_source.reset()
    assert not gpu_source.available(gpu)
    del driver.errors[failure]
    texture.free()
    previous = driver.calls.copy()
    texture.free()
    assert driver.calls == previous
    assert not driver.handles and not gpu_source._QUARANTINED


def test_registration_is_retained_when_pop_fails(interop):
    driver, gpu, points = interop
    texture = gpu_source.PositionTexture()
    driver.errors['cuCtxPopCurrent_v2'] = 201
    with pytest.raises(RuntimeError, match='cuCtxPopCurrent'):
        texture.upload(gpu, points)
    assert texture.texture is not None and texture._resource.value == 10
    assert texture.copies == 0 and not gpu_source.available(gpu)
    previous = driver.calls.copy()
    with pytest.raises(RuntimeError, match='restoration is uncertain'):
        texture.free()
    assert driver.calls == previous and texture in gpu_source._QUARANTINED


def test_failed_pop_during_upload_does_not_publish_a_copy(interop):
    driver, gpu, points = interop
    texture = gpu_source.PositionTexture()
    texture.upload(gpu, points)
    driver.errors['cuCtxPopCurrent_v2'] = 201
    with pytest.raises(RuntimeError, match='cuCtxPopCurrent'):
        texture.upload(gpu, points)
    assert texture.copies == 1 and texture in gpu_source._QUARANTINED


def test_copy_error_preserved_when_cleanup_also_fails(interop):
    driver, gpu, points = interop
    texture = gpu_source.PositionTexture()
    texture.upload(gpu, points)
    driver.errors.update(cuMemcpy2DAsync_v2=999, cuGraphicsUnmapResources=204,
                         cuCtxPopCurrent_v2=201)
    with pytest.raises(RuntimeError, match='cuMemcpy2DAsync') as error:
        texture.upload(gpu, points)
    assert any('cuGraphicsUnmapResources' in note for note in error.value.__notes__)
    assert any('cuCtxPopCurrent' in note for note in error.value.__notes__)
    assert texture.copies == 1 and texture._mapped_stream is not None


def test_renderer_fallback_preserves_failed_unmap_owner(interop):
    driver, gpu, points = interop
    renderer = passes.LiquidPreviewRenderer()
    renderer._texture_shaders = object()
    texture = renderer._positions = gpu_source.PositionTexture()
    driver.errors['cuGraphicsUnmapResources'] = 999
    assert not renderer._upload_device(gpu, points, 1)
    assert renderer._positions is texture and renderer._pos_texture is None
    assert renderer.gpu_uploads == 0 and driver.handles == {10}
    assert not renderer.free()
    assert texture in gpu_source._QUARANTINED
    del driver.errors['cuGraphicsUnmapResources']
    assert renderer.free()
    assert renderer._positions is None and not driver.handles


def test_resize_waits_for_retirement_before_allocating_replacement(interop):
    driver, gpu, points = interop
    texture = gpu_source.PositionTexture()
    texture.upload(gpu, points)
    points.rows = 4
    driver.errors['cuGraphicsUnregisterResource'] = 999
    with pytest.raises(RuntimeError, match='cuGraphicsUnregisterResource'):
        texture.upload(gpu, points)
    assert driver.calls.count('cuGraphicsGLRegisterImage') == 1
    assert texture.size == (3, 2)
    del driver.errors['cuGraphicsUnregisterResource']
    texture.free()
    assert texture.upload(gpu, points) is texture.texture
    assert texture.size == (3, 4)
