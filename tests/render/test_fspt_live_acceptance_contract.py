"""Controls for the independent live-acceptance content oracle."""
import importlib.util
import hashlib
import json
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest


def _harness():
    path = Path(__file__).resolve().parents[1] / "acceptance/blender_fspt_live_acceptance.py"
    spec = importlib.util.spec_from_file_location("fspt_live_harness", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_live_content_oracle_rejects_frozen_geometry_even_with_new_solver_labels():
    accept = _harness()
    prior = {"timeline_frame": 4, "solver_frame": 3, "generation": 8, "state_revision": 3,
             "epoch": 2, "geometry_sha256": "retained-fluid"}
    fresh_labels = dict(prior, timeline_frame=5, solver_frame=4, generation=9, state_revision=4)
    pixels = np.ones((3, 4, 4), dtype=np.float32)
    with pytest.raises(accept.FrozenSurfaceError, match="solved state advanced but fluid geometry did not"):
        accept.verify_advance(prior, fresh_labels, pixels, pixels)


def test_live_content_oracle_rejects_image_unchanged_after_geometry_changes():
    accept = _harness()
    prior = {"timeline_frame": 4, "solver_frame": 3, "generation": 8, "state_revision": 3,
             "epoch": 2, "geometry_sha256": "old-positions"}
    result = dict(prior, timeline_frame=5, solver_frame=4, generation=9, state_revision=4,
                  geometry_sha256="new-positions")
    pixels = np.zeros((3, 4, 4), dtype=np.float32)
    with pytest.raises(AssertionError, match="completed image remained unchanged"):
        accept.verify_advance(prior, result, pixels, pixels)


def test_live_content_oracle_rejects_moving_image_with_stale_publication():
    accept = _harness()
    prior = {"timeline_frame": 4, "solver_frame": 3, "generation": 8, "state_revision": 3,
             "epoch": 2, "geometry_sha256": "old-positions"}
    result = dict(prior, timeline_frame=5, solver_frame=4, state_revision=4,
                  geometry_sha256="new-positions")
    pixels = np.zeros((3, 4, 4), dtype=np.float32)
    with pytest.raises(AssertionError, match="generation"):
        accept.verify_advance(prior, result, pixels, pixels + 0.1)


def test_surface_digest_depends_on_actual_positions_and_connectivity():
    accept = _harness()
    vertices = np.asarray([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    tris = np.asarray([[0, 1, 2]], dtype=np.int32)
    digest = accept.surface_digest(vertices, tris)
    assert digest != accept.surface_digest(vertices + 1, tris)
    assert digest != accept.surface_digest(vertices, tris[:, ::-1])
    assert digest == accept.surface_digest(np.vstack((vertices + 4, vertices)),
                                           tris + len(vertices))


@pytest.mark.parametrize("result", [{"PASS_THROUGH"}, {"CANCELLED"}, {"FINISHED"}])
def test_pause_requires_observed_stop_and_records_operator_status(result):
    accept = _harness()
    run = object.__new__(accept.LiveAcceptance)
    run.window = SimpleNamespace(screen=SimpleNamespace(is_animation_playing=True),
                                 scene=SimpleNamespace(frame_current=15))
    run.report = {"controls": {}}
    run.stage = "live"
    run.override = nullcontext

    def cancel(*, restore_frame):
        assert restore_frame is False
        run.window.screen.is_animation_playing = False
        return result

    run.bpy = SimpleNamespace(ops=SimpleNamespace(screen=SimpleNamespace(animation_cancel=cancel)))
    run.pause()
    receipt = run.report["controls"]["pause_transitions"][-1]
    assert receipt["operator_result"] == sorted(result)
    assert receipt["playing_before"] is True and receipt["playing_after"] is False
    assert receipt["frame_before"] == receipt["frame_after"] == 15


def test_pause_rejects_success_status_when_playback_did_not_stop():
    accept = _harness()
    run = object.__new__(accept.LiveAcceptance)
    run.window = SimpleNamespace(screen=SimpleNamespace(is_animation_playing=True),
                                 scene=SimpleNamespace(frame_current=15))
    run.report = {"controls": {}}
    run.stage = "live"
    run.override = nullcontext
    run.bpy = SimpleNamespace(ops=SimpleNamespace(screen=SimpleNamespace(
        animation_cancel=lambda **kwargs: {"FINISHED"})))
    with pytest.raises(AssertionError, match="Playback did not stop"):
        run.pause()


def key_mismatch_run(tmp_path, *, key=None, pixels_available=True):
    """Exercise the real acceptance boundary with immutable captured inputs."""
    module = _harness()
    run = object.__new__(module.LiveAcceptance)
    prior = {"timeline_frame": 4, "solver_frame": 3, "generation": 8,
             "state_revision": 3, "epoch": 2, "geometry_sha256": "old-geometry",
             "image_sha256": "old-image", "animation_playing": True,
             "telemetry": {"key": ["scene-a", "camera-a", 3, 2, 6, 31], "samples": 1}}
    candidate = dict(prior, timeline_frame=5, solver_frame=4, generation=9,
                     state_revision=4, geometry_sha256="new-geometry", image_sha256="new-image",
                     telemetry={"key": key or ["scene-b", "camera-b", 3, 2, 6, 31], "samples": 1})
    pixels = np.full((2, 3, 4), 0.25, dtype=np.float32) if pixels_available else None
    run.report = {"frames": [prior], "controls": {}}
    run.path, run.folder = tmp_path / "report.json", tmp_path
    run.stage, run.prior_pixels = "live", np.zeros((2, 3, 4), dtype=np.float32)
    run.playing_states = {(2, 3)}
    run.observe = lambda: (candidate, pixels)
    run.base = SimpleNamespace(
        sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest(),
        write_report=lambda path, report: path.write_text(json.dumps(report), encoding="utf-8"),
        checkpoint=lambda path, report, stage: path.write_text(json.dumps(report), encoding="utf-8"))
    return run, prior, candidate, pixels


@pytest.mark.parametrize(("index", "value", "field"), [
    (1, "camera-b", "camera_digest"), (2, 4, "width"), (3, 4, "height"),
    (4, 12, "max_bounces"), (5, 99, "seed"),
])
def test_fixed_key_rejection_saves_exact_request_and_raw_output(tmp_path, index, value, field):
    key = ["scene-b", "camera-a", 3, 2, 6, 31]
    key[index] = value
    run, prior, candidate, pixels = key_mismatch_run(tmp_path, key=key)
    with pytest.raises(AssertionError, match="keep camera, resolution and trace settings fixed"):
        run.accept_live()
    saved = json.loads(run.path.read_text())
    receipt = saved["key_mismatches"][0]
    assert receipt["expected_key"] == ["scene-a", "camera-a", 3, 2, 6, 31]
    assert receipt["actual_key"] == key
    assert receipt["expected_fixed_tail"] == ["camera-a", 3, 2, 6, 31]
    assert receipt["actual_fixed_tail"] == key[1:]
    assert receipt["differing_fields"] == [field]
    assert receipt["differences"] == {field: {"expected": prior["telemetry"]["key"][index], "actual": value}}
    assert receipt["stage"] == "live" and receipt["accepted_live_count"] == 1
    assert receipt["candidate"]["generation"] == 9 and receipt["candidate"]["epoch"] == 2
    assert receipt["candidate"]["geometry_sha256"] == "new-geometry"
    raw = receipt["rejected_output"]
    assert raw["status"] == "SAVED"
    np.testing.assert_array_equal(np.load(raw["path"], allow_pickle=False), pixels)
    assert raw["sha256"] == hashlib.sha256(Path(raw["path"]).read_bytes()).hexdigest()
    assert run.report["frames"] == [prior] and run.playing_states == {(2, 3)}
    # Later mutable telemetry cannot rewrite the preserved rejected request.
    candidate["telemetry"]["key"][index] = "later-mutation"
    assert run.report["key_mismatches"][0] == receipt


def test_scene_digest_only_change_remains_accepted(tmp_path):
    run, _, candidate, _ = key_mismatch_run(tmp_path, key=["scene-b", "camera-a", 3, 2, 6, 31])
    run.accept_live()
    assert run.report["frames"][-1] is candidate and len(run.report["frames"]) == 2
    assert not run.report.get("key_mismatches")


def test_combined_fixed_key_changes_all_survive_receipt(tmp_path):
    run, _, _, _ = key_mismatch_run(tmp_path, key=["scene-b", "camera-b", 4, 5, 12, 99])
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    assert run.report["key_mismatches"][0]["differing_fields"] == [
        "camera_digest", "width", "height", "max_bounces", "seed"]


def test_report_write_failure_flushes_both_keys_and_keeps_original_rejection(tmp_path, capsys):
    run, prior, _, _ = key_mismatch_run(tmp_path)
    def denied(*args):
        raise PermissionError("persistent report lock")
    run.base.write_report = denied
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    out = capsys.readouterr().out
    line = next(line for line in out.splitlines() if line.startswith("FSPT-KEY-MISMATCH "))
    receipt = json.loads(line.partition(" ")[2])
    assert receipt["expected_key"] == ["scene-a", "camera-a", 3, 2, 6, 31]
    assert receipt["actual_key"] == ["scene-b", "camera-b", 3, 2, 6, 31]
    assert "persistent report lock" in str(receipt["persistence_errors"])
    assert run.report["frames"] == [prior]


def test_missing_rejected_pixels_is_explicit_without_losing_key_failure(tmp_path):
    run, prior, _, _ = key_mismatch_run(tmp_path, pixels_available=False)
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    receipt = json.loads(run.path.read_text())["key_mismatches"][0]
    assert receipt["rejected_output"]["status"] == "UNAVAILABLE"
    assert run.report["frames"] == [prior]


def test_recorder_exception_cannot_replace_fixed_key_assertion(tmp_path, capsys):
    run, prior, _, _ = key_mismatch_run(tmp_path)
    def broken(*args):
        raise RuntimeError("recorder failed")
    run.record_key_mismatch = broken
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    assert run.report["frames"] == [prior]
    assert "recorder failed" in capsys.readouterr().out


@pytest.mark.parametrize("failure", [KeyboardInterrupt, SystemExit])
def test_recorder_interruption_cannot_replace_known_key_rejection(tmp_path, failure, capsys):
    run, prior, _, _ = key_mismatch_run(tmp_path)
    def interrupted(*args):
        raise failure("diagnostic interrupted")
    run.record_key_mismatch = interrupted
    try:
        run.accept_live()
    except BaseException as exc:
        observed = exc
    else:
        pytest.fail("mismatched fixed key was accepted")
    assert isinstance(observed, AssertionError) and "keep camera" in str(observed)
    assert run.report["frames"] == [prior]
    assert failure.__name__ in capsys.readouterr().out


def test_rejected_image_capture_is_bounded_without_materializing_large_arrays(tmp_path):
    run, prior, candidate, _ = key_mismatch_run(tmp_path)
    pixels = np.broadcast_to(np.zeros(1, dtype=np.float32), (32 * 1024 * 1024,))
    run.observe = lambda: (candidate, pixels)
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    receipt = json.loads(run.path.read_text())["key_mismatches"][0]
    assert receipt["rejected_output"]["status"] == "OVER_BUDGET"
    assert not list(tmp_path.glob("*.npy")) and run.report["frames"] == [prior]


def test_raw_capture_failure_is_explicit_and_does_not_erase_keys(tmp_path, monkeypatch):
    run, prior, _, _ = key_mismatch_run(tmp_path)
    def denied(*args, **kwargs):
        raise PermissionError("raw write denied")
    monkeypatch.setattr(np, "save", denied)
    with pytest.raises(AssertionError, match="keep camera"):
        run.accept_live()
    receipt = json.loads(run.path.read_text())["key_mismatches"][0]
    assert receipt["rejected_output"]["status"] == "FAILED"
    assert "raw write denied" in receipt["rejected_output"]["reason"]
    assert receipt["expected_key"] == ["scene-a", "camera-a", 3, 2, 6, 31]
    assert run.report["frames"] == [prior]
