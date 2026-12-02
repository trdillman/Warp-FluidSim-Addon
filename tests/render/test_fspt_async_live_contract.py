"""Owned asynchronous images require independent evaluated-geometry receipts."""
import importlib.util
from collections import Counter, deque
from pathlib import Path
from threading import Event, get_ident, local
from types import SimpleNamespace

import numpy as np
import pytest

from fluidSim_warp_blender51.fspt.contracts import Material, SceneSnapshot


def harness():
    path = Path(__file__).resolve().parents[1] / "acceptance/blender_fspt_async_live_acceptance.py"
    spec = importlib.util.spec_from_file_location("async_live_harness", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scene():
    return SceneSnapshot(np.eye(3), [[0, 1, 2]], [0], (Material(kind="glass"),), (0, 0, 0), 1)


def test_bounded_worker_never_waits_for_pending_audit_or_admits_unbounded_work():
    module = harness()
    assert hasattr(module, "GeometryAuditWorker"), "bounded independent audit worker missing"
    entered, release = Event(), Event()
    owner = get_ident()
    def check(value):
        assert get_ident() != owner
        entered.set()
        assert release.wait(5)
        return value
    worker = module.GeometryAuditWorker(check, max_bytes=10)
    try:
        assert worker.submit("first", 6, "audited")
        assert entered.wait(5)
        assert worker.poll() == {}
        assert not worker.submit("second", 5, "too much memory")
        assert worker.submit("second", 4, "second audit")
        assert not worker.submit("third", 0, "too many jobs")
        release.set()
        worker.close()
        assert worker.poll() == {"first": "audited", "second": "second audit"}
        assert worker.reserved_bytes == 0
        assert not worker.submit("closed", 1, None)
    finally:
        release.set()
        worker.close()


def test_worker_propagates_independent_geometry_mismatch():
    module = harness()
    assert hasattr(module, "checked_geometry_audit"), "worker geometry check missing"
    snapshot = scene()
    points, faces = np.array(snapshot.vertices), np.array(snapshot.triangles)
    with pytest.raises(AssertionError, match="independent evaluated"):
        module.checked_geometry_audit(snapshot, points + 1, faces, {})
    receipt = module.checked_geometry_audit(snapshot, points, faces, {"source_generation": 3})
    assert receipt["snapshot_digest"] == snapshot.digest
    assert receipt["geometry_sha256"] == module.fluid_geometry(snapshot)[0]
    assert receipt["source_generation"] == 3


def test_worker_failure_is_not_a_missing_or_successful_receipt():
    module = harness()
    assert hasattr(module, "GeometryAuditWorker"), "bounded independent audit worker missing"
    def broken(value):
        raise AssertionError("independent geometry mismatch")
    worker = module.GeometryAuditWorker(broken)
    worker.submit("bad", 1, None)
    worker.close()
    with pytest.raises(AssertionError, match="independent geometry mismatch"):
        worker.poll()


def test_independent_read_owns_immutable_arrays_and_clears_blender_mesh(monkeypatch):
    module = harness()
    points, faces = np.eye(3, dtype=np.float32), np.array([[0, 1, 2]], dtype=np.int32)
    class Collection:
        def __init__(self, values):
            self.values = values
        def __len__(self):
            return len(self.values)
        def foreach_get(self, name, destination):
            destination[:] = self.values.ravel()
    mesh = SimpleNamespace(vertices=Collection(points), loop_triangles=Collection(faces),
                           calc_loop_triangles=lambda: None)
    cleared = []
    evaluated = SimpleNamespace(matrix_world=np.eye(4), to_mesh=lambda **kwargs: mesh,
                                to_mesh_clear=lambda: cleared.append(True))
    surface = SimpleNamespace(evaluated_get=lambda graph: evaluated)
    owned_points, owned_faces = module.independent_arrays(object(), surface, max_vertices=3, max_faces=1)
    points[:] = 99
    np.testing.assert_array_equal(owned_points, np.eye(3))
    np.testing.assert_array_equal(owned_faces, [[0, 1, 2]])
    with pytest.raises(ValueError):
        owned_points.setflags(write=True)
    assert cleared == [True]
    with pytest.raises(AssertionError, match="reservation"):
        module.independent_arrays(object(), surface, max_vertices=2, max_faces=1)
    assert cleared == [True, True]


def test_completed_worker_receipt_cannot_be_relabelled_for_another_snapshot():
    module, snapshot = harness(), scene()
    audit = module.checked_geometry_audit(snapshot, snapshot.vertices, snapshot.triangles, {})
    audit["snapshot_digest"] = "foreign"
    with pytest.raises(AssertionError, match="another immutable snapshot"):
        module.join_geometry_audit(snapshot, {snapshot.digest: audit})


def test_vertex_heavy_mesh_cannot_exceed_worker_copy_and_transform_budget():
    module = harness()
    assert hasattr(module, "audit_reservation"), "conservative transform peak reservation missing"
    # A mesh with many loose vertices still transforms all its points. The
    # float64 transform and float32 cast coexist with the snapshot and read.
    snapshot = SimpleNamespace(vertices=SimpleNamespace(nbytes=5_000_000 * 12),
                               triangles=np.array([[0, 1, 2]], dtype=np.int32))
    worker = module.GeometryAuditWorker(lambda: None)
    try:
        assert not worker.available(module.audit_reservation(snapshot))
    finally:
        worker.close()


def test_missing_independent_capture_receipt_rejects_an_owned_image():
    with pytest.raises(AssertionError, match="no independent"):
        harness().join_geometry_audit(scene(), {})


def test_geometry_receipt_must_match_actual_submitted_positions():
    module, snapshot = harness(), scene()
    with pytest.raises(AssertionError, match="differs from independently audited"):
        module.join_geometry_audit(snapshot, {snapshot.digest: {
            "geometry_sha256": "different-actual-geometry", "evaluated_triangle_count": 1}})
    digest, count = module.fluid_geometry(snapshot)
    audit = {"geometry_sha256": digest, "evaluated_triangle_count": count}
    assert module.join_geometry_audit(snapshot, {snapshot.digest: audit}) is audit


def test_draw_observer_joins_presented_snapshot_when_latest_capture_already_changed():
    module = harness()
    run = object.__new__(module.AsyncLiveAcceptance)
    run.callback = local()
    run.window, run.area, run.region = object(), object(), object()
    context = SimpleNamespace(window=run.window, area=run.area, region=run.region)
    old, newest = object(), object()
    frame = SimpleNamespace(key=("captured-old",), samples=1)
    renderer = SimpleNamespace(_view=SimpleNamespace(snapshot=newest, presented_snapshot=old,
                                                     presentable=frame), _texture_frame=frame,
                               _view_info={"status": "COMPLETE"})
    def draw(*args):
        run.engine._DRAW_COUNT += 1
    run.engine = SimpleNamespace(FSPTRenderEngine=SimpleNamespace(view_draw=draw), _DRAW_COUNT=0)
    run.stage = "live"
    run.observer_error = None
    run.last_draw_identity = None
    run.report = {"draw_observer": {"entered": 0, "matched": 0}}
    run.pending = deque(maxlen=4)
    run.drop_counts = Counter()
    seen = []
    def joined(context, graph, observed, snapshot, info, started):
        seen.append(snapshot)
        return {}, np.ones((1, 1, 4))
    run.capture_owned_draw = joined
    run.observe_draw()(renderer, context, object())
    assert run.observer_error is None
    assert seen == [old] and len(run.pending) == 1


def test_soak_rejects_frozen_pixels_when_independently_audited_geometry_changes():
    module = harness()
    prior = {"epoch": 1, "timeline_frame": 2, "solver_frame": 1, "state_revision": 1,
             "generation": 1, "geometry_sha256": "actual-old", "telemetry": {"key": ["old", "camera"]}}
    current = dict(prior, timeline_frame=3, solver_frame=2, state_revision=2, generation=2,
                   geometry_sha256="actual-new", telemetry={"key": ["new", "camera"]})
    pixels = np.ones((2, 3, 4))
    with pytest.raises(AssertionError, match="completed pixels remained frozen"):
        module.verify_soak_advance(prior, current, pixels, pixels)
    assert module.verify_soak_advance(prior, current, pixels, pixels + 0.1) == pytest.approx(0.1)


def test_soak_rejects_new_pixels_with_reused_source_identity():
    prior = {"epoch": 1, "timeline_frame": 2, "solver_frame": 1, "state_revision": 1,
             "generation": 1, "geometry_sha256": "actual-old", "telemetry": {"key": ["old", "camera"]}}
    pixels = np.ones((2, 3, 4))
    with pytest.raises(AssertionError, match="did not advance"):
        harness().verify_soak_advance(prior, prior, pixels, pixels + 0.1)


@pytest.mark.parametrize(("index", "value", "field"), [
    (1, "camera-b", "camera_digest"), (2, 4, "width"), (3, 4, "height"),
    (4, 12, "max_bounces"), (5, 99, "seed"),
])
def test_soak_records_each_fixed_key_rejection_before_counting(tmp_path, index, value, field):
    from test_fspt_live_acceptance_contract import key_mismatch_run
    run, prior, current, pixels = key_mismatch_run(tmp_path)
    current["telemetry"]["key"] = ["scene-b", "camera-a", 3, 2, 6, 31]
    current["telemetry"]["key"][index] = value
    run.stage = "soak"
    run.report["soak"] = {"new_states": 11, "changed_images": 10}
    with pytest.raises(AssertionError, match="Soak changed its ray/quality settings"):
        harness().verify_soak_advance(prior, current, run.prior_pixels, pixels,
                                      record_key_mismatch=run.record_key_mismatch)
    receipt = run.report["key_mismatches"][0]
    assert receipt["stage"] == "soak" and receipt["accepted_soak_count"] == 11
    assert receipt["differing_fields"] == [field]
    assert receipt["expected_key"] == ["scene-a", "camera-a", 3, 2, 6, 31]
    assert receipt["actual_key"] == current["telemetry"]["key"]
    assert run.report["soak"] == {"new_states": 11, "changed_images": 10}


def test_soak_recorder_failure_preserves_original_assertion_and_guard_order(capsys):
    prior = {"epoch": 1, "timeline_frame": 2, "solver_frame": 1, "state_revision": 1,
             "generation": 1, "geometry_sha256": "old", "telemetry": {"key": ["old", "camera"]}}
    current = dict(prior, timeline_frame=3, solver_frame=2, state_revision=2, generation=2,
                   geometry_sha256="new", telemetry={"key": ["new", "other-camera"]})
    pixels = np.ones((2, 3, 4))
    calls = []
    def broken(*args):
        calls.append(args)
        raise PermissionError("recorder denied")
    module = harness()
    with pytest.raises(AssertionError, match="Soak changed its ray/quality settings"):
        module.verify_soak_advance(prior, current, pixels, pixels + 0.1, record_key_mismatch=broken)
    assert len(calls) == 1
    assert "recorder denied" in capsys.readouterr().out
    current["epoch"] = 9
    with pytest.raises(AssertionError, match="crossed a solver epoch"):
        module.verify_soak_advance(prior, current, pixels, pixels + 0.1, record_key_mismatch=broken)
    assert len(calls) == 1


# Optional visibility instrumentation exercises the actual observer/wrappers;
# Blender drawing and screenshot operators are the controlled external boundary.
class VisibilityPointer:
    def __init__(self, token, **values):
        self.token = token
        self.__dict__.update(values)

    def as_pointer(self):
        return self.token


def visibility_run(module, tmp_path, monkeypatch):
    from contextlib import contextmanager
    from itertools import count
    from fluidSim_warp_blender51.fspt.contracts import CameraSnapshot

    clock = count(10.0, 0.001)
    monkeypatch.setattr(module.time, "monotonic", lambda: next(clock))
    scene_data = SimpleNamespace(fspt=SimpleNamespace(resolution_percentage=25), frame_current=8)
    region_data = SimpleNamespace(perspective_matrix=np.eye(4), view_perspective="CAMERA",
                                  view_camera_zoom=0.0, view_camera_offset=(0.0, 0.0))
    region = VisibilityPointer(3, width=1200, height=800)
    area = VisibilityPointer(2, tag_redraw=lambda: None)
    window = VisibilityPointer(1, scene=scene_data, screen=SimpleNamespace(is_animation_playing=True))
    context = SimpleNamespace(window=window, area=area, region=region,
                              region_data=region_data, scene=scene_data)
    selected_windows = []

    @contextmanager
    def override(**kwargs):
        selected_windows.append(kwargs["window"])
        yield

    context.temp_override = override
    bpy = SimpleNamespace(context=context)
    args = SimpleNamespace(json_out=tmp_path / "report.json", audit_worker=False,
                           visibility_trace=True, visibility_trace_events=64,
                           visibility_screen_seconds=1.0, visibility_screen_interval=0.5)
    run = module.AsyncLiveAcceptance(bpy, SimpleNamespace(), args)
    run.window, run.area, run.region = window, area, region
    run.stage = "live"
    run.folder.mkdir()
    frame = SimpleNamespace(key=("scene", "camera", 300, 200, 6, 31), samples=1,
                            publications=())
    request = SimpleNamespace(camera=CameraSnapshot(np.eye(4)), width=300, height=200,
                              max_bounces=6, seed=31, target_samples=1, device="cuda:0")
    view = SimpleNamespace(snapshot=object(), presented_snapshot=object(), presentable=frame,
                           request=request, backend=None, dirty=False, closed=False,
                           needs_tick=False, key=frame.key)
    renderer = VisibilityPointer(4, _view=view, _texture_frame=frame,
                                 _location=(1, 2, 3), _next_update=0.0)
    renderer._view_info = {
        "status": "COMPLETE", "key": frame.key, "samples": 1,
        "sources": [{"epoch": 2, "generation": 8, "state_revision": 7, "state_ready_at": 9.0}],
        "presentation": {"status": "CURRENT", "publication_age_seconds": 0.04,
                         "solver_state_age_seconds": 0.6}}
    def draw(*args):
        if renderer._view_info["status"] == "COMPLETE":
            run.engine._DRAW_COUNT += 1
    run.engine = SimpleNamespace(FSPTRenderEngine=SimpleNamespace(view_draw=draw), _DRAW_COUNT=0,
                                 LAST_VIEWPORT_INFO={"status": "ERROR", "key": ["foreign"]})
    run.capture_owned_draw = lambda *args: ({}, np.ones((1, 1, 4)))
    draw_observed = run.observe_draw()
    run.visibility.observe_request(renderer, context, scene_data, request)
    run.base.sha = lambda path: __import__("hashlib").sha256(Path(path).read_bytes()).hexdigest()
    def screenshot(*, filepath):
        Path(filepath).write_bytes(b"original screenshot fixture")
        return {"FINISHED"}
    bpy.ops = SimpleNamespace(screen=SimpleNamespace(screenshot=screenshot))
    return SimpleNamespace(run=run, renderer=renderer, context=context, frame=frame,
                           draw=draw_observed, selected_windows=selected_windows, request=request)


def test_visibility_arguments_default_off_and_capture_is_bounded(monkeypatch):
    module = harness()
    monkeypatch.setattr(module.sys, "argv", ["acceptance", "--", "--json-out", "report.json"])
    args = module.arguments()
    assert not args.visibility_trace and args.visibility_screen_seconds == 0
    assert args.visibility_screen_interval == 0.5
    for flags in (["--visibility-screen-seconds", "1"],
                  ["--visibility-trace", "--visibility-screen-seconds", "31"],
                  ["--visibility-trace", "--visibility-screen-interval", "0.01"],
                  ["--visibility-trace", "--visibility-trace-events", "1000000"]):
        monkeypatch.setattr(module.sys, "argv", ["acceptance", "--", "--json-out", "report.json", *flags])
        with pytest.raises(SystemExit):
            module.arguments()


def test_optional_visibility_records_transitions_before_same_frame_dedup(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    f.renderer._view_info["presentation"]["status"] = "RETAINED"
    f.draw(f.renderer, f.context, object())
    f.renderer._view_info = {"status": "WAITING", "reason": "Retained image publication age exceeded 250 ms"}
    f.draw(f.renderer, f.context, object())
    f.renderer._view_info = {"status": "ERROR", "error": "device failed"}
    f.draw(f.renderer, f.context, object())
    events = f.run.visibility.trace.snapshot()["events"]
    assert [event["state"] for event in events if event["kind"] == "draw"] == [
        "CURRENT", "RETAINED", "WAITING", "ERROR"]
    assert len(f.run.pending) == 1, "visibility tracing must not disable image deduplication"
    assert events[0]["publication_age_seconds"] == 0.04
    assert events[0]["solver_state_age_seconds"] == 0.6
    assert events[2]["reason"].endswith("250 ms")
    assert events[0]["draw_finished_at"] >= events[0]["draw_started_at"]


def test_optional_visibility_ignores_foreign_regions(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    foreign = SimpleNamespace(**vars(f.context))
    foreign.region = VisibilityPointer(99, width=1200, height=800)
    f.draw(f.renderer, foreign, object())
    assert f.run.visibility.trace.snapshot()["events"] == []
    assert not f.run.pending


def test_visibility_request_context_retains_actual_camera_and_region_change(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    first = f.run.visibility.snapshot()["request_changes"][-1]
    f.context.region_data.view_camera_zoom = 0.25
    f.context.region_data.view_camera_offset = (0.125, -0.25)
    f.run.visibility.observe_request(f.renderer, f.context, f.context.scene, f.request)
    changed = f.run.visibility.snapshot()["request_changes"][-1]
    assert first["context"]["raw_region_size"] == [1200, 800]
    assert first["context"]["resolution_percentage"] == 25
    assert first["context"]["requested_size"] == [300, 200]
    assert first["context"]["camera_digest"] == f.request.camera.digest
    assert first["context"]["inverse_view_projection"] == np.eye(4).tolist()
    assert first["context"]["view_camera_zoom"] == 0.0
    assert changed["context"]["view_camera_zoom"] == 0.25
    assert changed["context"]["view_camera_offset"] == [0.125, -0.25]
    assert "view_camera_zoom" in changed["changed_fields"]


def test_visibility_screen_capture_uses_owned_metadata_and_window(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    path = f.run.folder / "owned.png"
    receipt = f.run.visibility.capture_screen(path, expected={"telemetry": {
        "key": f.frame.key, "samples": 1}})
    assert path.read_bytes() == b"original screenshot fixture"
    assert receipt["correlation"] == "BRACKETED"
    assert receipt["before"]["event_sequence"] == receipt["after"]["event_sequence"]
    assert receipt["before"]["key"] == list(f.frame.key)
    assert receipt["before"]["view_identity"]["region"] == 3
    assert f.selected_windows == [f.run.window]
    assert receipt["capture_finished_at"] >= receipt["capture_started_at"]
    assert receipt["sha256"] == f.run.base.sha(path)
    assert f.run.visibility.snapshot()["trace"]["continuous_visible_status"] == "NOT_EVALUATED"


def test_visibility_screen_capture_marks_transition_race(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    def screenshot(*, filepath):
        Path(filepath).write_bytes(b"original raced screenshot")
        f.renderer._view_info = {"status": "WAITING", "reason": "expired during capture"}
        f.draw(f.renderer, f.context, object())
        return {"FINISHED"}
    f.run.bpy.ops.screen.screenshot = screenshot
    receipt = f.run.visibility.capture_screen(f.run.folder / "raced.png")
    assert receipt["correlation"] == "RACE"
    assert receipt["before"]["state"] == "CURRENT"
    assert receipt["after"]["state"] == "WAITING"
    assert f.run.visibility.trace.snapshot()["coverage"]["explicit_gap_count"] >= 1


def test_visibility_screen_capture_rejects_missing_owned_correlation(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    receipt = f.run.visibility.capture_screen(f.run.folder / "unobserved.png")
    assert receipt["correlation"] == "MISSING"
    assert receipt["before"] is None
    assert receipt["after"] is None
    assert f.run.visibility.trace.snapshot()["coverage"]["explicit_gap_count"] >= 1


def test_visibility_never_captures_screen_inside_draw(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.run.callback.drawing = True
    with pytest.raises(AssertionError, match="draw"):
        f.run.visibility.capture_screen(f.run.folder / "forbidden.png")
    assert not (f.run.folder / "forbidden.png").exists()


def test_visibility_stage_changes_break_observation_scope(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    f.run.change_stage("soak")
    f.draw(f.renderer, f.context, object())
    trace = f.run.visibility.trace.snapshot()
    assert trace["coverage"]["explicit_gap_count"] >= 1
    assert trace["coverage"]["scope_change_count"] == 1


def test_visibility_logging_failure_cannot_replace_original_image_observation(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    def broken(**kwargs):
        raise RuntimeError("trace sink unavailable")
    monkeypatch.setattr(f.run.visibility.trace, "record_draw", broken)
    f.draw(f.renderer, f.context, object())
    assert f.run.observer_error is None
    assert len(f.run.pending) == 1
    assert f.run.visibility.snapshot()["error_count"] == 1


def test_visibility_pump_keeps_actual_action_and_swallowed_rejection(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    class NotReady(Exception):
        pass
    bridge = SimpleNamespace()
    def reject(*args, **kwargs):
        raise NotReady("Retained image publication age exceeded 250 ms")
    bridge.validate_publications = lambda *args, **kwargs: None
    bridge.validate_viewport_publications = reject
    class State:
        closed = dirty = False
        needs_tick = True
        request = f.request
        backend = None
        snapshot = presented_snapshot = presentable = None
        def tick(self, eligible, *, presentation_eligible=None):
            stamps = (SimpleNamespace(epoch=4, generation=9, state_ready_at=7.0),)
            assert eligible(stamps)
            assert not presentation_eligible(stamps)
            return "capture"
    class Engine:
        def _request(self, context, scene):
            return f.request
        def view_update(self, context, graph):
            return "unchanged-update"
        def _pump_view(self):
            def current(stamps):
                bridge.validate_publications(None, stamps)
                return True
            def retained(stamps):
                try:
                    bridge.validate_viewport_publications(None, stamps)
                except NotReady:
                    return False
                return True
            self._view.tick(current, presentation_eligible=retained)
            return True
    renderer = Engine()
    renderer._location, renderer._view = (1, 2, 3), State()
    renderer._view_info, renderer._texture_frame, renderer._next_update = {}, None, 0.0
    engine = SimpleNamespace(FSPTRenderEngine=Engine)
    f.run.visibility.install(engine, bridge, State)
    try:
        assert renderer._pump_view() is True
        event = f.run.visibility.trace.snapshot()["events"][-1]
        assert event["action"] == "capture"
        assert event["eligibility"]["tick_called"]
        assert [item["eligible"] for item in event["eligibility"]["decisions"]] == [True, False]
        assert "exceeded 250 ms" in event["rejection_reason"]
        assert event["eligibility"]["decisions"][0]["sources"][0]["epoch"] == 4
        assert event["eligibility"]["decisions"][1]["sources"][0]["state_ready_at"] == 7.0
    finally:
        for guard in reversed(f.run.guards):
            guard.stop()


def test_visibility_requires_a_real_nonempty_screenshot_output(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    f.run.bpy.ops.screen.screenshot = lambda **kwargs: {"FINISHED"}
    receipt = f.run.visibility.capture_screen(f.run.folder / "missing.png")
    assert receipt["correlation"] == "ERROR"
    assert "output" in receipt["reason"].lower()
    assert "sha256" not in receipt


def test_visibility_screen_budget_exhaustion_stops_sampling_without_reusing_receipt(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.run.visibility.capture_count = 128
    f.run.visibility.screen_tick()
    assert f.run.visibility.screen_status == "INCOMPLETE"
    assert not f.run.visibility.captures
    assert list(f.run.folder.glob("*.png")) == []


def test_visibility_screen_window_never_starts_captures_after_deadline(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    now = [20.0]
    f.run.visibility.clock = lambda: now[0]
    f.run.visibility.screen_tick()
    now[0] = 20.5
    f.run.visibility.screen_tick()
    now[0] = 21.0
    f.run.visibility.screen_tick()
    now[0] = 25.0
    f.run.visibility.screen_tick()
    assert len(list(f.run.folder.glob("visibility-window-*.png"))) == 2
    assert f.run.visibility.screen_status == "COMPLETE"


def test_visibility_request_change_history_is_bounded_and_loss_explicit(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    for index in range(100):
        f.context.region_data.view_camera_zoom = float(index + 1)
        f.run.visibility.observe_request(f.renderer, f.context, f.context.scene, f.request)
    report = f.run.visibility.snapshot()
    assert len(report["request_changes"]) == 64
    assert report["request_change_count"] == 101
    assert report["request_changes_dropped"] == 37
    assert report["request_changes"][-1]["context"]["view_camera_zoom"] == 100.0


def test_visibility_timing_keeps_capture_audit_and_backend_poll_cost_separate(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.run.visibility.timed("scene_capture", lambda: "snapshot")
    f.run.visibility.timed("independent_audit", lambda: "receipt")
    assert f.run.visibility.timed("backend_collect", lambda: None) is None
    report = f.run.visibility.snapshot()
    assert set(report["cpu_timings"]) == {"scene_capture", "independent_audit", "backend_collect"}
    assert all(row["count"] == 1 and row["total_seconds"] > 0 for row in report["cpu_timings"].values())
    assert report["cpu_events"][-1]["detail"]["result"] == "pending"


@pytest.mark.parametrize("mode", ["idle_close", "nested_foreign", "original_error"])
def test_visibility_pump_lifecycle_and_foreign_scope_preserve_original_behavior(tmp_path, monkeypatch, mode):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    bridge = SimpleNamespace(validate_publications=lambda *a, **k: None,
                             validate_viewport_publications=lambda *a, **k: {"status": "CURRENT"})
    class State:
        needs_tick = dirty = closed = False
        request, backend, snapshot, presentable = f.request, None, None, None
        def tick(self, *args, **kwargs):
            bridge.validate_publications(None, ())
            return "idle"
    class Engine:
        def _request(self, context, scene):
            return f.request
        def view_update(self, context, graph):
            return None
        def _pump_view(self):
            if self.foreign:
                bridge.validate_viewport_publications(None, ())
                return False
            if mode == "idle_close":
                self._view = self._location = None
                return False
            if mode == "original_error":
                raise ValueError("original product failure")
            foreign._pump_view()
            self._view.tick(lambda _: True)
            return True
    owned, foreign = Engine(), Engine()
    for item, location, flag in ((owned, (1, 2, 3), False), (foreign, (1, 2, 999), True)):
        item.foreign, item._location, item._view = flag, location, State()
        item._view_info, item._texture_frame, item._next_update = {}, None, 0.0
    f.run.visibility.install(SimpleNamespace(FSPTRenderEngine=Engine), bridge, State)
    try:
        if mode == "original_error":
            def fail_to_record(**kwargs):
                raise RuntimeError("diagnostic sink failed")
            monkeypatch.setattr(f.run.visibility.trace, "record_pump", fail_to_record)
            with pytest.raises(ValueError, match="original product failure"):
                owned._pump_view()
            assert f.run.visibility.error_count == 1
        elif mode == "idle_close":
            assert owned._pump_view() is False
            event = f.run.visibility.trace.snapshot()["events"][-1]
            assert event["action"] == "no_tick"
            assert not event["eligibility"]["tick_called"]
            assert not event["eligibility"]["after"]["view_present"]
        else:
            assert owned._pump_view() is True
            events = f.run.visibility.trace.snapshot()["events"]
            assert len(events) == 1
            assert [item["boundary"] for item in events[0]["eligibility"]["decisions"]] == ["validate_publications"]
    finally:
        for guard in reversed(f.run.guards):
            guard.stop()


def test_optional_visibility_preserves_rejected_key_recorder_and_native_context(tmp_path):
    from test_fspt_live_acceptance_contract import key_mismatch_run

    module = harness()
    base_run, prior, current, pixels = key_mismatch_run(tmp_path)
    run = object.__new__(module.AsyncLiveAcceptance)
    run.__dict__.update(vars(base_run))
    run.visibility = module.VisibilityObserver(run)
    prior["native_request_context"] = {"camera_digest": "first", "view_camera_zoom": 0.0}
    current["native_request_context"] = {"camera_digest": "second", "view_camera_zoom": 0.01}
    prior["visibility_event_sequence"], current["visibility_event_sequence"] = 7, 8
    current["telemetry"]["key"][1] = "different-camera"
    with pytest.raises(AssertionError, match="Visual proof must keep"):
        run.accept_live()
    context = run.report["visibility_key_mismatch_context"]
    assert context["prior"]["camera_digest"] == "first"
    assert context["rejected"]["view_camera_zoom"] == 0.01
    assert context["rejected_draw_event"] == 8
    assert run.report["key_mismatches"][0]["differing_fields"] == ["camera_digest"]


def test_visibility_failure_snapshot_does_not_replace_active_exception(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    observed = []
    def stop_without_exit(run):
        observed.append((module.traceback.format_exc(), run.report.get("visibility")))
    monkeypatch.setattr(module.reference.LiveAcceptance, "fail", stop_without_exit)
    try:
        raise AssertionError("original acceptance rejection")
    except AssertionError:
        f.run.fail()
    assert "original acceptance rejection" in observed[0][0]
    assert observed[0][1]["trace"]["continuous_visible_status"] == "NOT_EVALUATED"


def test_visibility_failed_backend_collection_is_not_labelled_pending(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    def broken():
        raise RuntimeError("checked CUDA completion failed")
    with pytest.raises(RuntimeError, match="checked CUDA"):
        f.run.visibility.timed("backend_collect", broken)
    detail = f.run.visibility.snapshot()["cpu_events"][-1]["detail"]
    assert detail["result"] == "error"
    assert "checked CUDA completion failed" in detail["error"]


def test_visibility_screenshot_metadata_time_is_separate_from_operator(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    f.run.visibility.capture_screen(f.run.folder / "metadata.png")
    timings = f.run.visibility.snapshot()["cpu_timings"]
    assert timings["screen_capture"]["count"] == 1
    assert timings["screen_metadata"]["count"] == 1


def test_visibility_failed_changed_camera_draw_cannot_reuse_previous_context(tmp_path, monkeypatch):
    from fluidSim_warp_blender51.fspt.contracts import CameraSnapshot

    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    previous = f.run.visibility.copy(f.run.visibility.latest_draw)
    f.request.camera = CameraSnapshot(np.diag([2.0, 1.0, 1.0, 1.0]))
    f.run.visibility.observe_request(f.renderer, f.context, f.context.scene, f.request)
    f.frame.key = ("scene-b", "camera-b", 300, 200, 6, 31)
    f.renderer._view_info["key"] = f.frame.key
    f.renderer._view.key = f.frame.key
    def failed_record(**kwargs):
        raise RuntimeError("second draw recorder failed")
    monkeypatch.setattr(f.run.visibility.trace, "record_draw", failed_record)
    f.draw(f.renderer, f.context, object())
    assert f.run.visibility.latest_draw is None
    current = f.run.visibility.current_draw
    assert current["key"] == list(f.frame.key)
    assert current["native_request_context"]["camera_digest"] == f.request.camera.digest
    assert current["native_request_context"] != previous["native_request_context"]
    row = {}
    f.run.visibility.annotate_draw(row, f.frame, current["draw_started_at"])
    assert row["native_request_context"]["camera_digest"] == f.request.camera.digest
    assert "visibility_event_sequence" not in row
    assert f.run.visibility.binding() is None


def test_visibility_live_checkpoint_stays_compact_at_default_trace_capacity(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    visibility = f.run.visibility
    visibility.trace = type(visibility.trace)(max_events=8192)
    visibility.clock = lambda: 10000.0
    f.run.refresh_visibility_report()
    initial_bytes = len(module.json.dumps(f.run.report["visibility"]).encode())
    detail = {"matrix": [index * 0.01 for index in range(16)],
              "region": [2100, 1192], "camera": "a" * 64, "reason": "x" * 2048}
    for index in range(8192):
        visibility.trace.record_pump(observed_at=float(index), action="pending",
                                     request_identity=detail, eligibility={"before": detail})
    def forbidden_full_snapshot(**kwargs):
        raise AssertionError("full history serialization reached a live checkpoint")
    monkeypatch.setattr(visibility, "snapshot", forbidden_full_snapshot)
    f.run.refresh_visibility_report()
    report = f.run.report["visibility"]
    assert report["trace"]["summary"]["event_count"] == 8192
    assert report["trace"]["events"] == []
    assert report["raw_trace"]["status"] == "PENDING"
    assert visibility.error_count == 0
    size = len(module.json.dumps(report).encode())
    assert size < 16000 and size <= initial_bytes + 2048


def test_visibility_raw_trace_is_written_once_after_observation_stops(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.draw(f.renderer, f.context, object())
    f.run.refresh_visibility_report(ending=True)
    report = f.run.report["visibility"]
    raw = report["raw_trace"]
    assert raw["status"] == "WRITTEN"
    path = Path(raw["path"])
    assert raw["sha256"] == f.run.base.sha(path)
    original = path.read_bytes()
    content = module.json.loads(original)
    assert content["trace"]["events"][0]["state"] == "CURRENT"
    assert content["observations_stopped_at"] is not None
    assert all(raw[name] >= 0 for name in ("snapshot_seconds", "serialization_seconds",
                                         "write_seconds", "sha256_seconds"))
    f.draw(f.renderer, f.context, object())
    f.run.refresh_visibility_report(ending=True)
    assert path.read_bytes() == original
    assert f.run.visibility.trace.snapshot()["summary"]["draw_counts"]["CURRENT"] == 1
    assert report["trace"]["continuous_visible_status"] == "NOT_EVALUATED"


def test_visibility_raw_write_failure_preserves_original_acceptance_exception(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    f.run.visibility.raw_path = tmp_path / "missing-directory" / "trace.json"
    observed = []
    def stop_without_exit(run):
        observed.append((module.traceback.format_exc(), run.report["visibility"]["raw_trace"]))
    monkeypatch.setattr(module.reference.LiveAcceptance, "fail", stop_without_exit)
    try:
        raise AssertionError("original rejection during trace failure")
    except AssertionError:
        f.run.fail()
    assert "original rejection during trace failure" in observed[0][0]
    assert observed[0][1]["status"] == "ERROR"
    assert "sha256" not in observed[0][1]


def test_visibility_times_report_json_and_write_without_patching_global_json(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    original_dumps = module.json.dumps
    base = SimpleNamespace(json=module.json)
    def write(path, value):
        path.write_text(base.json.dumps(value), encoding="utf-8")
        return "written"
    base.write_report = write
    f.run.visibility.install_report_writer(base)
    try:
        target = tmp_path / "checkpoint.json"
        assert base.write_report(target, {"owned": True}) == "written"
        assert module.json.dumps is original_dumps
        assert module.json.loads(target.read_text()) == {"owned": True}
        assert f.run.visibility.timings["report_json_serialization"]["count"] == 1
        assert f.run.visibility.timings["report_write_callback"]["count"] == 1
    finally:
        for guard in reversed(f.run.guards):
            guard.stop()


def test_visibility_journal_records_owned_receipts_only_outside_draw(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    observer = f.run.visibility
    with monkeypatch.context() as guard:
        guard.setattr(observer.journal, "_write", lambda _data: pytest.fail("journal IO inside observation hook"))
        f.draw(f.renderer, f.context, object())
        observer.record_timing("independent_audit", 11.0, 11.02)
        observer.capture_screen(f.run.folder / "journal-screen.png")
    assert not observer.journal.path.exists()
    observer.flush_journal(force=True)
    rows = [module.json.loads(line) for line in observer.journal.path.read_text().splitlines()]
    assert rows[0]["record"] == "header"
    assert rows[0]["metadata"]["helper_sha256"] == f.run.base.sha(observer.helper_path)
    assert rows[0]["metadata"]["run_report_path"] == str(f.run.path)
    kinds = {row["kind"] for row in rows if row["record"] == "event"}
    assert {"request_change", "draw", "cpu_timing", "screen_capture"} <= kinds
    audit = next(row for row in rows if row.get("kind") == "cpu_timing"
                 and row["payload"]["boundary"] == "independent_audit")
    assert audit["payload"]["stage"] == "live"


def test_visibility_periodic_journal_flush_has_no_timing_feedback(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    observer = f.run.visibility
    f.draw(f.renderer, f.context, object())
    observer.flush_journal(force=True)
    first = observer.journal.summary()
    assert first["pending_events"] == 0
    before = observer.journal.path.read_bytes()
    for _ in range(4):
        observer.flush_journal(force=True)
    assert observer.journal.path.read_bytes() == before
    assert observer.journal.summary()["pending_events"] == 0
    assert observer.journal.summary()["timings"]["flush_count"] == first["timings"]["flush_count"]


def test_visibility_journal_failure_preserves_acceptance_exception_and_final_raw(tmp_path, monkeypatch):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    def denied(_data):
        raise PermissionError("journal write denied")
    monkeypatch.setattr(f.run.visibility.journal, "_write", denied)
    captured = []
    def fail_without_exit(run):
        captured.append((module.traceback.format_exc(), run.report["visibility"]))
    monkeypatch.setattr(module.reference.LiveAcceptance, "fail", fail_without_exit)
    try:
        raise AssertionError("original product rejection")
    except AssertionError:
        f.run.fail()
    original, report = captured[0]
    assert "original product rejection" in original
    assert report["journal"]["status"] == "ERROR"
    assert report["raw_trace"]["status"] == "WRITTEN"
    assert Path(report["raw_trace"]["path"]).is_file()


@pytest.mark.parametrize("failure", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("boundary", ["copy", "checkpoint", "finalize"])
def test_visibility_diagnostic_interrupt_preserves_fixed_key_failure_report(tmp_path, monkeypatch,
                                                                          failure, boundary):
    from test_fspt_live_acceptance_contract import key_mismatch_run
    module = harness()
    reference_run, prior, current, pixels = key_mismatch_run(tmp_path)
    run = object.__new__(module.AsyncLiveAcceptance)
    run.__dict__.update(reference_run.__dict__)
    run.frozen_payload = None
    run.visibility = module.VisibilityObserver(run)
    def diagnostic_failure(*args, **kwargs):
        raise failure("injected diagnostic interruption")
    monkeypatch.setattr(run.visibility, boundary, diagnostic_failure)
    if boundary == "checkpoint":
        monkeypatch.setattr(run.visibility.trace, "mark_coverage_gap", diagnostic_failure)
    exits = []
    monkeypatch.setattr(module.reference.os, "_exit", exits.append)
    try:
        run.accept_live()
    except BaseException as original:
        assert isinstance(original, AssertionError)
        assert "keep camera, resolution and trace settings fixed" in str(original)
        try:
            run.fail()
        except BaseException as diagnostic:
            pytest.fail(f"diagnostic replaced original fixed-key failure: {diagnostic!r}")
    else:
        pytest.fail("fixed-key mismatch was accepted")
    report = module.json.loads(run.path.read_text())
    assert report["status"] == "FAILED"
    assert "keep camera, resolution and trace settings fixed" in report["error"]
    assert "injected diagnostic interruption" not in report["error"]
    assert report["key_mismatches"][0]["actual_key"] == current["telemetry"]["key"]
    assert run.visibility.error_count > 0 and exits == [1]


@pytest.mark.parametrize("failure", [KeyboardInterrupt, SystemExit])
def test_visibility_diagnostic_protection_does_not_swallow_product_interrupt(tmp_path, monkeypatch, failure):
    module = harness()
    f = visibility_run(module, tmp_path, monkeypatch)
    original = failure("original product callback interruption")
    def product():
        raise original
    def diagnostic(*args, **kwargs):
        raise SystemExit("secondary diagnostic interruption")
    monkeypatch.setattr(f.run.visibility, "record_timing", diagnostic)
    with pytest.raises(failure) as observed:
        f.run.visibility.timed("scene_capture", product)
    assert observed.value is original
