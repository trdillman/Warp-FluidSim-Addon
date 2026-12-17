"""Render visibility rules for Blender instances collected by the water tracer."""

from types import SimpleNamespace

import pytest

from fluidSim_warp_blender51.fspt_rt import scene


@pytest.mark.parametrize("display_type", ["WIRE", "BOUNDS"])
def test_renderable_meshes_with_viewport_display_modes(monkeypatch, display_type):
    mesh = SimpleNamespace(type="MESH", display_type=display_type, hide_render=False)
    domain = SimpleNamespace(type="MESH", display_type="WIRE", hide_render=False, role="domain")
    output = SimpleNamespace(type="MESH", display_type="TEXTURED", hide_render=False)
    monkeypatch.setattr(scene, "is_fluid_object", lambda obj: obj is output)
    assert not scene._skip_object(mesh, domain)
    assert scene._skip_object(domain, domain)
    assert scene._skip_object(output, domain)
    mesh.hide_render = True
    assert scene._skip_object(mesh, domain)
