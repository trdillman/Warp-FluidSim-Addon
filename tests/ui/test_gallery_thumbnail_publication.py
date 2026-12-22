from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.demos import render_gallery_thumbnails as thumbnails


@pytest.mark.parametrize("outcome, payload", [
    ({"CANCELLED"}, b"\x89PNG\r\n\x1a\npartial"),
    ({"FINISHED"}, None),
    ({"FINISHED"}, b""),
    ({"FINISHED"}, b"invalid"),
])
def test_failed_render_preserves_existing_thumbnail(tmp_path, monkeypatch, outcome, payload):
    destination = tmp_path / "demo.png"
    destination.write_bytes(b"previous image")
    render = SimpleNamespace(filepath=str(destination))

    def render_still(*, write_still):
        assert write_still
        if payload is not None:
            Path(render.filepath).write_bytes(payload)
        return outcome

    monkeypatch.setattr(thumbnails, "bpy", SimpleNamespace(
        ops=SimpleNamespace(render=SimpleNamespace(render=render_still)),
    ))

    with pytest.raises(RuntimeError, match="thumbnail render did not write"):
        thumbnails._publish_thumbnail(render, str(destination))

    assert destination.read_bytes() == b"previous image"
    assert render.filepath == str(destination)
    assert list(tmp_path.iterdir()) == [destination]
