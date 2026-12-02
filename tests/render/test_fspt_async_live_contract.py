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
