from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import pytest


@pytest.fixture
def thumbnail_module(monkeypatch, tmp_path):
    bpy = SimpleNamespace(ops=SimpleNamespace(render=SimpleNamespace()))
    script = Path(__file__).resolve().parents[2] / "tools/demos/render_gallery_thumbnails.py"
    with monkeypatch.context() as modules:
        modules.setitem(sys.modules, "bpy", bpy)
        functions = runpy.run_path(str(script))
    globals_ = functions["render_demo"].__globals__
    globals_["REPO"] = str(tmp_path)
    return globals_, bpy


@pytest.mark.parametrize("outcome, payload", [
    ({"CANCELLED"}, b"\x89PNG\r\n\x1a\npartial"),
    ({"FINISHED"}, None),
    ({"FINISHED"}, b""),
    ({"FINISHED"}, b"invalid"),
    ({"FINISHED"}, b"\x89PNG\r\n\x1a\nx"),
])
def test_failed_render_preserves_existing_thumbnail(tmp_path, thumbnail_module, outcome, payload):
    module, bpy = thumbnail_module
    extension = tmp_path / "fluidSim_warp_blender51"
    extension.mkdir()
    destination = extension / "demo.png"
    destination.write_bytes(b"previous image")
    render = SimpleNamespace(filepath=str(destination))

    def render_still(*, write_still):
        assert write_still
        assert Path(render.filepath).is_relative_to(tmp_path / "artifacts")
        assert not Path(render.filepath).is_relative_to(extension)
        if payload is not None:
            Path(render.filepath).write_bytes(payload)
        return outcome

    bpy.ops.render.render = render_still

    with pytest.raises(RuntimeError, match="thumbnail render did not write"):
        module["_publish_thumbnail"](render, str(destination))

    assert destination.read_bytes() == b"previous image"
    assert render.filepath == str(destination)
    assert list(extension.iterdir()) == [destination]
    assert list((tmp_path / "artifacts").iterdir()) == []


@pytest.mark.parametrize("failure", ["frame", "camera"])
def test_thumbnail_setup_failure_disables_live(monkeypatch, thumbnail_module, failure):
    module, bpy = thumbnail_module
    scene = SimpleNamespace(fluidsim=SimpleNamespace(live=False), frame_start=1)
    bpy.context = SimpleNamespace(window=SimpleNamespace(scene=scene))
    bpy.ops.wm = SimpleNamespace(read_homefile=lambda **_: None)
    bpy.ops.fluidsim = SimpleNamespace(load_demo=lambda **_: {"FINISHED"})
    module["enable_repo_addon"] = lambda *_, **__: None

    def fail(*_):
        raise RuntimeError(failure)

    scene.frame_set = fail if failure == "frame" else lambda _: None
    module["_frame_camera"] = fail
    bridge = SimpleNamespace(
        session=lambda: SimpleNamespace(active=True, frame_stats=True, last_frame=37),
    )
    monkeypatch.setitem(
        sys.modules, "fluidSim_warp_blender51.blender", SimpleNamespace(scene_bridge=bridge),
    )

    with pytest.raises(RuntimeError, match=failure):
        module["render_demo"]("dam_break")

    assert scene.fluidsim.live is False
