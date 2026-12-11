"""Independent gate checks for expanded evaluated functional evidence."""

import copy
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from tools import run_production_gate as gate

LIVE = "blender_fspt_async_live_acceptance.py"
LIFECYCLE = "blender_fspt_async_viewport_acceptance.py"
P1 = "blender_fspt_acceptance.py"
REFERENCE = "blender_fspt_live_acceptance.py"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def retained(folder, name, *, key="raw_pixels", value=None):
    path = folder / name
    path.write_bytes((name if value is None else value).encode())
    return {key: str(path), key + "_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def common(tmp_path, name):
    package = tmp_path / "fluidSim_warp_blender51"
    package.mkdir()
    (package / "__init__.py").write_bytes(b"candidate\n")
    source_hash = hashlib.sha256(b"candidate\n").digest()
    tree_hash = hashlib.sha256(b"__init__.py\0" + source_hash).hexdigest()
    verifiers = tmp_path / "tests" / "acceptance"
    verifiers.mkdir(parents=True)
    for script in (LIVE, LIFECYCLE, P1, REFERENCE):
        (verifiers / script).write_text(script, encoding="utf-8")
    folder = tmp_path / "run" / "originals"
    folder.mkdir(parents=True)
    report = {
        "status": "VERIFIED", "stage": "complete", "verifier_sha256": digest(name),
        "addon": str(package / "__init__.py"), "python_tree_sha256": tree_hash,
        "blender_build": "certified-build", "python": "certified-python",
        "runtime": {"warp": "1.19.0", "device": "cuda:0", "gpu": "certified-gpu",
                    "warp_path": str(tmp_path / "warp" / "__init__.py")},
        "elapsed_seconds": 900.0,
    }
    return report, folder


def live_row(folder, number, *, label=None, epoch=1, scene=10, playing=True, samples=1):
    key = [digest(f"snapshot-{scene}-{epoch}-{number}"), digest("fixed-camera"), 525, 298, 6, 31]
    geometry = digest(f"geometry-{number}")
    source = {"scene_token": scene, "owner_token": [20, "FluidSim Output"], "epoch": epoch,
              "generation": number, "channel": "EVALUATED_MESH", "source": "LIVE",
              "timeline_frame": number + 1, "source_timeline_frame": number + 1,
              "solver_frame": number, "state_revision": number * 10,
              "state_ready_at": float(number), "simulation_time": number / 24}
    audit = {"source_generation": number, "source_epoch": epoch, "source_scene": scene,
             "snapshot_digest": key[0], "geometry_sha256": geometry,
             "evaluated_vertex_count": 30, "evaluated_triangle_count": 20}
    return {
        **source, "animation_playing": playing, "geometry_sha256": geometry,
        "rendered_surface_sha256": geometry, "image_sha256": digest(f"image-{number}-{samples}"),
        "image_mean_abs_delta": 0.01, "capture_audit": audit,
        "evaluated_vertex_count": 30, "evaluated_triangle_count": 20,
        "presentation_status": "RETAINED", "presented_at_observer": number + 0.1,
        "publication_to_draw_seconds": 0.09, "solver_state_to_draw_seconds": 0.1,
        "requested_frame_at_draw": number + 2,
        "telemetry": {"key": key, "width": 525, "height": 298, "samples": samples,
                      "status": "COMPLETE", "backend": "warp-cuda-async-v1",
                      "transport": "host-pinned-rgba32f", "device": "cuda:0",
                      "scene_frame": number + 1, "draw_count": number * 20 + samples,
                      "sources": [copy.deepcopy(source)]},
        **retained(folder, (label or f"live-{number}") + ".npy"),
    }


def live_report(tmp_path):
    report, folder = common(tmp_path, LIVE)
    demo = tmp_path / "demos" / "dam_break.blend"
    demo.parent.mkdir()
    demo.write_bytes(b"BLENDER-authored")
    frames = [live_row(folder, n) for n in range(1, 241)]
    baseline = live_row(folder, 8, label="paused-baseline", playing=False)
    refined = live_row(folder, 8, label="paused-refinement", playing=False, samples=8)
    refined.update(retained(folder, "paused-refinement.png", key="screenshot"))
    frozen_prior = live_row(folder, 241, label="frozen-baseline", playing=False)
    frozen = live_row(folder, 242, label="frozen-control")
    for field in ("geometry_sha256", "rendered_surface_sha256", "image_sha256"):
        frozen[field] = frozen_prior[field]
    frozen["capture_audit"]["geometry_sha256"] = frozen_prior["geometry_sha256"]
    reset = live_row(folder, 1, label="reset", epoch=2, playing=False)
    reopened = live_row(folder, 1, label="reopen", epoch=3, scene=11)
    report.update(
        fixture_helper_sha256=digest(P1), reference_verifier_sha256=digest(REFERENCE),
        input_blend=str(demo), input_blend_sha256=hashlib.sha256(demo.read_bytes()).hexdigest(),
        **retained(folder, "prepared.blend", key="prepared_blend"),
        requested_states=240, requested_soak_seconds=600.0, frames=frames,
        proof_boundary="independent evaluated geometry at capture joined to completed draw",
        performance_scope="instrumented functional proof; authoritative solver-ready age unmeasured",
        viewport={"route": "EVALUATED_MESH", "live_samples": 1, "paused_samples": 8,
                  "seed": 31, "max_bounces": 6, "resolution_percentage": 25},
        capture_audit_count=400, async_boundary_calls={"submit": 400, "collect": 400, "close": 1},
        draw_observer={"entered": 500, "matched": 400},
        controls={
            "domain_ownership": {"domain_geometry_omitted": True, "ordinary_geometry_retained": True},
            "paused_baseline": baseline, "pause_refine": refined,
            "freeze": {"fault_hits": 2, "rejected": "solved state advanced but fluid geometry did not",
                       "suppressed_payload_geometry_sha256": [digest("suppressed-1"), digest("suppressed-2")],
                       "prior": frozen_prior, "observed": frozen},
            "mutation_cadence": {"fault": "InjectedSurfaceMutation", "cadence": 2, "failed": "ERROR",
                                 "skip": "ERROR", "prior_generation": 242, "recovered_generation": 243,
                                 "previous_geometry": digest("before"), "mutated_geometry": digest("after"),
                                 "solver_frame": 242},
            "sync_warning": {"warning": "Render input synchronization failed: FSPT live sync control",
                             "attempt": 244, "generation": 244, "solver_frame": 242},
            "reset": {"prior": copy.deepcopy(frames[0]), "observed": reset},
            "reopen": {"particle_count": 256000, "observed": reopened},
            "pause_transitions": [{"playing_before": True, "playing_after": False,
                                   "frame_before": 9, "frame_after": 9}],
        },
        soak={"status": "VERIFIED", "elapsed_seconds": 600.0, "new_states": 100,
              "changed_images": 99, "maximum_image_capacity": 156450,
              "samples": [live_row(folder, 300, label="soak-000", epoch=3, scene=11),
                          live_row(folder, 400, label="soak-060", epoch=3, scene=11)]},
    )
    return report, ["--states", "240", "--soak-seconds", "600", "--blend", str(demo)]


def viewport_row(folder, label, region, *, camera=None, snapshot="initial", samples=8):
    key = [digest(snapshot), digest(camera or f"camera-{region}"), 250, 298, 6, 31]
    return {
        "status": "COMPLETE", "backend": "warp-cuda-async-v1", "transport": "host-pinned-rgba32f",
        "device": "cuda:0", "key": key, "width": 250, "height": 298, "samples": samples,
        "region_id": region, "content_sha256": digest(f"{label}-{region}"),
        "sample_observations": [{"samples": 1, "key": key, "draw_count": 1},
                                {"samples": samples, "key": key, "draw_count": 2}],
        **retained(folder, f"{label}-{region}.npy", key="pixels"),
    }


def lifecycle_report(tmp_path):
    report, folder = common(tmp_path, LIFECYCLE)
    stages = {}
    for label, count in (("initial", 1), ("two_views", 2), ("world_reassignment", 2),
                         ("after_final", 2), ("last_cycle", 2)):
        stages[label] = {
            "views": [viewport_row(folder, label, i + 1, snapshot=(
                "initial" if label in {"initial", "two_views"} else "new-world")) for i in range(count)],
            "sizes": [[1200 if count == 1 else 600, 700] for _ in range(count)],
            **retained(folder, label + ".png", key="screenshot"),
        }
    stages["two_views"]["common_grid_rgb_mean_absolute_delta"] = 0.05
    stages["world_reassignment"]["mean_absolute_deltas"] = {"1": 0.1, "2": 0.1}
    final = viewport_row(folder, "final", 99, samples=32)
    final.pop("pixels")
    final.pop("pixels_sha256")
    final.update(retained(folder, "final.exr", key="exr"))
    final.update(retained(folder, "final.png", key="png"))
    report.update(
        scope="static native callback/resource qualification; no live-performance claim",
        fixture_sha256=digest(P1), stages=stages, completed_cycles=50,
        cycles=[{"cycle": n, "retired_backends": 2, "stream_retirements": 2 * n + 1}
                for n in range(1, 51)],
        stream_retirements=[{"device": "cuda:0", "result": 0} for _ in range(103)],
        maximum_pending_jobs=1, maximum_active_backends=3, maximum_combined_image_capacity=200000,
        final_admission={"pending_before": 1, "owned_waits": 33, "viewport_owned_waits": 1},
        renders={"final-with-pending-view": final},
        calls={"submit": 200, "collect": 200, "close": 103, "admitted": 150,
               "backend_created": 103, "draw": 300, "update": 100, "extract": 100,
               "final": 1, "final_owned_wait": 33, "final_viewport_owned_wait": 1},
    )
    return report, ["--lifecycle-cycles", "50"]


def launch(monkeypatch, tmp_path, script, report, arguments):
    run = tmp_path / "run"
    run.mkdir(exist_ok=True)
    path = run / "report.json"
    monkeypatch.setattr(gate, "ROOT", tmp_path)
    monkeypatch.setattr(gate, "_RUN_DIRECTORY", run)
    monkeypatch.setattr(gate, "_FSPT_REPORTS", {})
    monkeypatch.setattr(gate, "_QUALIFICATION", {"observed_environment": {
        "warp_version": "1.19.0", "gpu_model": "certified-gpu",
        "warp_loaded_path": str(tmp_path / "warp" / "__init__.py"),
        "blender_build": "certified-build", "python_version": "certified-python"}})

    def process(command, **kwargs):
        path.write_text(json.dumps(report), encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "ASYNC-FUNCTIONAL-PASS\n")

    monkeypatch.setattr(gate.subprocess, "run", process)
    gate._run("expanded functional", ["blender", "--python", "tests/acceptance/" + script,
              "--", "--json-out", str(path), *arguments],
              reject_output=True, expect_marker="ASYNC-FUNCTIONAL-PASS")
    return path


@pytest.mark.parametrize("script", [LIVE, LIFECYCLE])
def test_async_gate_rejects_status_only_report(monkeypatch, tmp_path, script):
    arguments = ["--states", "240", "--soak-seconds", "600"] if script == LIVE else ["--lifecycle-cycles", "50"]
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, script, {"status": "VERIFIED"}, arguments)
    assert not (tmp_path / "run/report.receipt.json").exists()


@pytest.mark.parametrize(("script", "factory"), [(LIVE, live_report), (LIFECYCLE, lifecycle_report)])
def test_complete_functional_report_retains_and_rechecks_originals(monkeypatch, tmp_path, script, factory):
    report, arguments = factory(tmp_path)
    path = launch(monkeypatch, tmp_path, script, report, arguments)
    receipt = json.loads(path.with_suffix(".receipt.json").read_text())
    originals = receipt["evidence_files"]
    assert len(originals) >= (249 if script == LIVE else 16)
    assert receipt["invocation"][-len(arguments):] == arguments
    original = Path(next(iter(originals)))
    original.write_bytes(b"changed after validation")
    with pytest.raises(RuntimeError, match="original evidence changed"):
        gate._fspt_report_manifest()


@pytest.mark.parametrize(("field", "value"), [
    ("stage", "soak"), ("verifier_sha256", "0" * 64), ("python_tree_sha256", "0" * 64),
    ("reference_verifier_sha256", "0" * 64), ("fixture_helper_sha256", "0" * 64),
    ("input_blend_sha256", "0" * 64), ("requested_states", 239),
    ("requested_soak_seconds", 599.99),
])
def test_live_rejects_incomplete_identity_or_request(monkeypatch, tmp_path, field, value):
    report, arguments = live_report(tmp_path)
    report[field] = value
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, LIVE, report, arguments)


@pytest.mark.parametrize("corruption", [
    "truncated_frames", "duplicate_state", "changed_fixed_key", "geometry_join",
    "duplicate_geometry", "missing_controls", "refinement_advances_solver", "frozen_control_missing",
    "mutation_not_recovered", "reset_reuses_epoch", "reopen_reuses_source", "missing_soak",
    "short_soak", "running_soak", "no_changed_soak_image", "missing_soak_samples",
    "missing_raw", "tampered_raw", "missing_prepared_blend", "wrong_runtime",
])
def test_live_rejects_missing_or_contradictory_functional_proof(monkeypatch, tmp_path, corruption):
    report, arguments = live_report(tmp_path)
    frames, controls = report["frames"], report["controls"]
    if corruption == "truncated_frames":
        frames.pop()
    elif corruption == "duplicate_state":
        frames[-1] = copy.deepcopy(frames[-2])
    elif corruption == "changed_fixed_key":
        frames[-1]["telemetry"]["key"][-1] = 32
    elif corruption == "geometry_join":
        frames[-1]["capture_audit"]["geometry_sha256"] = digest("foreign")
    elif corruption == "duplicate_geometry":
        row = frames[-1]
        for field in ("geometry_sha256", "rendered_surface_sha256"):
            row[field] = frames[-2][field]
        row["capture_audit"]["geometry_sha256"] = row["geometry_sha256"]
    elif corruption == "missing_controls":
        report["controls"] = {}
    elif corruption == "refinement_advances_solver":
        controls["pause_refine"]["solver_frame"] += 1
    elif corruption == "frozen_control_missing":
        controls.pop("freeze")
    elif corruption == "mutation_not_recovered":
        controls["mutation_cadence"]["recovered_generation"] = 242
    elif corruption == "reset_reuses_epoch":
        controls["reset"]["observed"]["epoch"] = frames[0]["epoch"]
    elif corruption == "reopen_reuses_source":
        controls["reopen"]["observed"] = copy.deepcopy(controls["reset"]["observed"])
    elif corruption == "missing_soak":
        report.pop("soak")
    elif corruption == "short_soak":
        report["soak"]["elapsed_seconds"] = 599.99
    elif corruption == "running_soak":
        report["soak"]["status"] = "RUNNING"
    elif corruption == "no_changed_soak_image":
        report["soak"]["changed_images"] = 0
    elif corruption == "missing_soak_samples":
        report["soak"]["samples"] = []
    elif corruption == "missing_raw":
        Path(frames[-1]["raw_pixels"]).unlink()
    elif corruption == "tampered_raw":
        Path(frames[-1]["raw_pixels"]).write_bytes(b"tampered")
    elif corruption == "missing_prepared_blend":
        Path(report["prepared_blend"]).unlink()
    elif corruption == "wrong_runtime":
        report["runtime"]["gpu"] = "foreign-gpu"
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, LIVE, report, arguments)


@pytest.mark.parametrize("corruption", [
    "49_cycles", "truncated_cycles", "duplicate_cycle", "failed_retirement", "short_retirements",
    "two_pending", "missing_stage", "missing_final", "no_pending_final", "missing_original",
    "tampered_original", "wrong_fixture", "same_cameras", "no_world_change",
])
def test_lifecycle_rejects_incomplete_execution(monkeypatch, tmp_path, corruption):
    report, arguments = lifecycle_report(tmp_path)
    if corruption == "49_cycles":
        report["completed_cycles"] = 49
    elif corruption == "truncated_cycles":
        report["cycles"].pop()
    elif corruption == "duplicate_cycle":
        report["cycles"][-1]["cycle"] = 49
    elif corruption == "failed_retirement":
        report["stream_retirements"][-1]["result"] = 1
    elif corruption == "short_retirements":
        report["stream_retirements"] = report["stream_retirements"][:99]
    elif corruption == "two_pending":
        report["maximum_pending_jobs"] = 2
    elif corruption == "missing_stage":
        report["stages"].pop("last_cycle")
    elif corruption == "missing_final":
        report["renders"] = {}
    elif corruption == "no_pending_final":
        report["final_admission"]["pending_before"] = 0
    elif corruption == "missing_original":
        Path(report["stages"]["last_cycle"]["views"][0]["pixels"]).unlink()
    elif corruption == "tampered_original":
        Path(report["stages"]["initial"]["screenshot"]).write_bytes(b"tampered")
    elif corruption == "wrong_fixture":
        report["fixture_sha256"] = "0" * 64
    elif corruption == "same_cameras":
        rows = report["stages"]["two_views"]["views"]
        rows[1]["key"][1] = rows[0]["key"][1]
    elif corruption == "no_world_change":
        report["stages"]["world_reassignment"]["mean_absolute_deltas"]["1"] = 0
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, LIFECYCLE, report, arguments)


@pytest.mark.parametrize(("script", "factory", "arguments"), [
    (LIVE, live_report, ["--states", "239", "--soak-seconds", "600"]),
    (LIVE, live_report, ["--states", "240", "--soak-seconds", "599.99"]),
    (LIVE, live_report, ["--states", "240", "--states", "240", "--soak-seconds", "600"]),
    (LIVE, live_report, ["--states", "240"]),
    (LIVE, live_report, ["--states", "300", "--soak-seconds", "600"]),
    (LIFECYCLE, lifecycle_report, ["--lifecycle-cycles", "49"]),
    (LIFECYCLE, lifecycle_report, ["--lifecycle-cycles", "51"]),
    (LIFECYCLE, lifecycle_report, []),
])
def test_short_or_ambiguous_invocation_cannot_qualify_expanded_scope(monkeypatch, tmp_path, script, factory, arguments):
    report, _ = factory(tmp_path)
    # Keep shortened reports internally consistent, so only the production
    # minimum can reject them; larger invocations separately test disagreement.
    if arguments[:2] == ["--states", "239"]:
        report["requested_states"] = 239
        report["frames"].pop()
    if "--soak-seconds" in arguments and arguments[arguments.index("--soak-seconds") + 1] == "599.99":
        report["requested_soak_seconds"] = report["soak"]["elapsed_seconds"] = 599.99
    if arguments == ["--lifecycle-cycles", "49"]:
        report["completed_cycles"] = 49
        report["cycles"].pop()
    if script == LIVE:
        arguments = [*arguments, "--blend", report["input_blend"]]
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, script, report, arguments)


@pytest.mark.parametrize(("script", "factory", "override"), [
    (LIVE, live_report, ["--states=24"]),
    (LIVE, live_report, ["--sta", "24"]),
    (LIVE, live_report, ["--states=240"]),
    (LIVE, live_report, ["--soak-seconds=0"]),
    (LIVE, live_report, ["--soak", "0"]),
    (LIVE, live_report, ["--blend={foreign}"]),
    (LIVE, live_report, ["--bl", "{foreign}"]),
    (LIVE, live_report, ["--json-out={foreign}"]),
    (LIVE, live_report, ["--json", "{foreign}"]),
    (LIVE, live_report, ["--deadline=1"]),
    (LIVE, live_report, ["--dea", "1"]),
    (LIVE, live_report, ["--deadline", "1800", "--deadline", "1"]),
    (LIFECYCLE, lifecycle_report, ["--lifecycle-cycles=1"]),
    (LIFECYCLE, lifecycle_report, ["--life", "1"]),
    (LIFECYCLE, lifecycle_report, ["--lifecycle-cycles=50"]),
    (LIFECYCLE, lifecycle_report, ["--json-out={foreign}"]),
])
def test_argparse_override_forms_cannot_rebind_qualified_invocation(
        monkeypatch, tmp_path, script, factory, override):
    report, arguments = factory(tmp_path)
    extra = [value.format(foreign=tmp_path / "foreign") for value in override]
    with pytest.raises(RuntimeError, match="FSPT evidence"):
        launch(monkeypatch, tmp_path, script, report, [*arguments, *extra])
    assert not (tmp_path / "run/report.receipt.json").exists()


@pytest.mark.parametrize(("script", "factory", "deadline"), [
    (LIVE, live_report, "1800"), (LIFECYCLE, lifecycle_report, "360"),
])
def test_canonical_optional_deadline_remains_accepted(monkeypatch, tmp_path, script, factory, deadline):
    report, arguments = factory(tmp_path)
    path = launch(monkeypatch, tmp_path, script, report, [*arguments, "--deadline", deadline])
    assert path.with_suffix(".receipt.json").exists()


@pytest.mark.parametrize("unchanged_count", [1, 2])
def test_frozen_control_requires_every_suppressed_payload_to_differ(monkeypatch, tmp_path, unchanged_count):
    report, arguments = live_report(tmp_path)
    frozen = report["controls"]["freeze"]
    frozen["suppressed_payload_geometry_sha256"][:unchanged_count] = (
        [frozen["prior"]["geometry_sha256"]] * unchanged_count)
    with pytest.raises(RuntimeError, match="frozen-surface negative control"):
        launch(monkeypatch, tmp_path, LIVE, report, arguments)


@pytest.mark.parametrize("total_seconds", [0.01, 599.99])
def test_total_duration_cannot_be_shorter_than_completed_soak(monkeypatch, tmp_path, total_seconds):
    report, arguments = live_report(tmp_path)
    report["elapsed_seconds"] = total_seconds
    with pytest.raises(RuntimeError, match="soak.*total|total.*soak"):
        launch(monkeypatch, tmp_path, LIVE, report, arguments)


def test_equal_total_and_soak_duration_is_not_rejected_by_the_duration_bound(monkeypatch, tmp_path):
    report, arguments = live_report(tmp_path)
    report["elapsed_seconds"] = report["soak"]["elapsed_seconds"]
    path = launch(monkeypatch, tmp_path, LIVE, report, arguments)
    assert path.with_suffix(".receipt.json").exists()


@pytest.mark.parametrize(("script", "factory"), [(LIVE, live_report), (LIFECYCLE, lifecycle_report)])
@pytest.mark.parametrize("hardlink", [True, False], ids=["hardlink-alias", "independent-same-bytes"])
def test_originals_must_be_distinct_files_but_may_have_identical_bytes(
        monkeypatch, tmp_path, script, factory, hardlink):
    report, arguments = factory(tmp_path)
    if script == LIVE:
        frozen = report["controls"]["freeze"]
        prior, current, key = frozen["prior"], frozen["observed"], "raw_pixels"
    else:
        prior, current = report["stages"]["two_views"]["views"]
        key = "pixels"
    first, second = Path(prior[key]), Path(current[key])
    if hardlink:
        second.unlink()
        try:
            second.hardlink_to(first)
        except OSError as exc:
            pytest.skip(f"Filesystem hardlinks unavailable: {exc}")
        assert second.samefile(first)
    else:
        second.write_bytes(first.read_bytes())
        assert not second.samefile(first)
    current[key + "_sha256"] = prior[key + "_sha256"]
    if hardlink:
        with pytest.raises(RuntimeError, match="distinct original"):
            launch(monkeypatch, tmp_path, script, report, arguments)
    else:
        path = launch(monkeypatch, tmp_path, script, report, arguments)
        receipt = json.loads(path.with_suffix(".receipt.json").read_text())
        assert receipt["evidence_files"][str(first)] == receipt["evidence_files"][str(second)]
