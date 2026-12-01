"""Inactive viewport ownership retires even after tracing becomes idle."""
import pytest
from test_fspt_engine_boundary import _present, adapter  # noqa: F401


@pytest.mark.parametrize("state", ["sample_goal", "error"])
@pytest.mark.parametrize("boundary", ["shading", "region", "engine"])
def test_idle_view_retires_when_its_region_stops_rendering(adapter, state, boundary):  # noqa: F811
    a = adapter
    _present(a)
    view = a.engine._view
    if state == "error":
        view.fail(ValueError("unsupported scene input"))
    assert not view.needs_tick
    if boundary == "shading":
        a.context.area.spaces.active.shading.type = "SOLID"
    elif boundary == "region":
        a.context.area.regions.clear()
    else:
        a.scene.render.engine = "BLENDER_EEVEE"

    a.calls.clear()
    assert a.module._pump_views() is None
    assert view.closed and view.backend is None
    assert a.engine._view is a.engine._unsubscribe is None
    assert view not in a.module._VIEW_LIFETIMES
    assert a.calls.count("close") == 1
    assert not {"extract", "submit"}.intersection(a.calls)


def test_active_idle_view_keeps_its_completed_image_without_optional_work(adapter):  # noqa: F811
    a = adapter
    frame = _present(a)
    view = a.engine._view
    assert not view.needs_tick
    a.calls.clear()

    assert a.module._pump_views() is not None
    assert a.engine._view is view and not view.closed
    assert view.presentable is frame
    assert not {"extract", "submit", "close"}.intersection(a.calls)


@pytest.mark.parametrize("identity", ["scene", "view_layer"])
def test_idle_view_requests_fresh_capture_when_its_window_source_changes(adapter, identity):  # noqa: F811
    a = adapter
    _present(a)
    view = a.engine._view
    assert not view.needs_tick
    getattr(a.context.window, identity).session_uid += 100
    a.calls.clear()

    assert a.engine._pump_view()
    assert view.dirty and view.snapshot is view.presentable is None
    assert "update" in a.calls
    assert not {"extract", "submit", "close"}.intersection(a.calls)
