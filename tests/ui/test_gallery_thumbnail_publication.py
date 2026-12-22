from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import pytest


@pytest.fixture
def thumbnail_publisher(monkeypatch):
    bpy = SimpleNamespace(ops=SimpleNamespace(render=SimpleNamespace()))
    script = Path(__file__).resolve().parents[2] / "tools/demos/render_gallery_thumbnails.py"
    with monkeypatch.context() as modules:
        modules.setitem(sys.modules, "bpy", bpy)
        publisher = runpy.run_path(str(script))["_publish_thumbnail"]
    return publisher, bpy.ops.render


@pytest.mark.parametrize("outcome, payload", [
    ({"CANCELLED"}, b"\x89PNG\r\n\x1a\npartial"),
    ({"FINISHED"}, None),
    ({"FINISHED"}, b""),
    ({"FINISHED"}, b"invalid"),
])
def test_failed_render_preserves_existing_thumbnail(tmp_path, thumbnail_publisher, outcome, payload):
    destination = tmp_path / "demo.png"
    destination.write_bytes(b"previous image")
    render = SimpleNamespace(filepath=str(destination))

    def render_still(*, write_still):
        assert write_still
        if payload is not None:
            Path(render.filepath).write_bytes(payload)
        return outcome

    publish, render_operator = thumbnail_publisher
    render_operator.render = render_still

    with pytest.raises(RuntimeError, match="thumbnail render did not write"):
        publish(render, str(destination))

    assert destination.read_bytes() == b"previous image"
    assert render.filepath == str(destination)
    assert list(tmp_path.iterdir()) == [destination]
