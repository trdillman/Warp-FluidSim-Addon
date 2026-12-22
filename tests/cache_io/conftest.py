import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


@pytest.fixture
def blender_absolute_volume_path(monkeypatch):
    """Resolve the absolute temporary paths used by host-only volume tests."""
    bpy = ModuleType("bpy")

    def abspath(value, *, library=None):
        assert Path(value).is_absolute()
        return value

    bpy.path = SimpleNamespace(abspath=abspath)
    monkeypatch.setitem(sys.modules, "bpy", bpy)
