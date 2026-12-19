"""Bind native FSPT ownership reports to current sources and retained originals.

The verifier performs numerical checks in Blender. This controller independently
requires its substantive cases, exact loaded code/runtime, and original files.
No status string, success marker, or zero process exit substitutes for those.
"""
from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

BROKER = "blender_fspt_viewport_backend_acceptance.py"
VIEWPORT = "blender_fspt_device_viewport_acceptance.py"
ASYNC_LIVE = "blender_fspt_async_live_acceptance.py"
ASYNC_VIEWPORT = "blender_fspt_async_viewport_acceptance.py"
SOURCES = {
    BROKER: {"fspt.viewport_backend", "fspt.device_backend", "fspt.device_scene",
             "fspt.device_scene_kernels", "fspt.backend", "fspt.async_backend",
             "fspt.surface_pool", "sim.device_surface", "runtime.cuda_driver",
             "blender.fspt_device_scene", "blender.fspt_bridge", "blender.surface_publication",
             "sim.surface", "sim.frame_output"},
    VIEWPORT: {"blender.fspt_engine", "blender.fspt_device_runtime", "blender.fspt_device_bridge",
               "blender.fspt_device_scene", "blender.fspt_bridge", "blender.output_publication",
               "blender.surface_publication", "blender.scene_bridge", "fspt.viewport",
               "fspt.viewport_backend", "fspt.final_handoff", "fspt.device_scene",
               "fspt.device_backend", "fspt.surface_pool", "fspt.async_backend"},
}
FINAL_ORDER = ("render_enter", "retirement_enter", "retirement_receipt", "final_backend_allocate",
               "final_backend_allocated", "final_backend_close_enter", "final_backend_closed", "render_exit")


def require(condition, reason):
    if not condition:
        raise RuntimeError("FSPT evidence: " + reason)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def python_tree(package):
    result = hashlib.sha256()
    for source in sorted(package.rglob("*.py")):
        result.update(source.relative_to(package).as_posix().encode() + b"\0")
        result.update(bytes.fromhex(sha(source)))
    return result.hexdigest()


class _OriginalFiles(dict):
    """Keep the receipt's path/hash map while checking physical file identity once."""

    def __init__(self):
        super().__init__()
        self.identities = set()

    def __setitem__(self, path, expected):
        observed = Path(path).stat()
        identity = observed.st_dev, observed.st_ino
        require(identity not in self.identities,
                "each required observation needs a distinct original file, not a hardlink alias")
        super().__setitem__(path, expected)
        self.identities.add(identity)


def original(parent, record, files, path_key="original", hash_key="original_sha256"):
    value, expected = record.get(path_key), record.get(hash_key)
    require(isinstance(value, str) and digest(expected), "missing original path or SHA-256")
    path = Path(value)
    require(path.is_absolute() and path.resolve().is_relative_to(parent.resolve()),
            "original must belong to this report directory")
    require(path.is_file() and not path.is_symlink() and path.stat().st_size > 0 and sha(path) == expected,
            "original changed, missing, or is a symbolic link: " + value)
    canonical = str(path.resolve())
    require(canonical not in files, "each required observation needs a distinct original")
    files[canonical] = expected


def _identity(root, name, report, context):
    package = root / "fluidSim_warp_blender51"
    scope = report.get("proof_boundary") if name == ASYNC_LIVE else report.get("scope")
    require(report.get("stage") == "complete" and isinstance(scope, str) and bool(scope),
            "incomplete scope/stage")
    require(report.get("verifier_sha256") == sha(root / "tests/acceptance" / name),
            "verifier source identity differs")
    require(Path(report.get("addon", "")).resolve() == (package / "__init__.py").resolve(),
            "loaded add-on is not the qualified source")
    require(report.get("python_tree_sha256") == python_tree(package), "loaded Python tree differs")
    # The expanded evaluated verifiers report tree identity, not loaded-module hashes.
    # Preserve the stronger per-module evidence requirement for its original two lanes.
    if name in SOURCES:
        loaded = report.get("loaded_sources")
        require(isinstance(loaded, dict) and SOURCES[name] <= loaded.keys(), "required loaded sources missing")
        for module, item in loaded.items():
            require(isinstance(module, str) and re.fullmatch(r"[a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)*", module),
                    "invalid source module")
            expected = package.joinpath(*module.split(".")).with_suffix(".py").resolve()
            require(isinstance(item, dict) and Path(item.get("path", "")).resolve() == expected,
                    "loaded module path differs: " + module)
            require(expected.is_file() and item.get("sha256") == sha(expected), "loaded source hash differs: " + module)
    runtime = report.get("runtime", {})
    require(isinstance(runtime, dict) and runtime.get("warp") == "1.19.0"
            and re.fullmatch(r"cuda:\d+", str(runtime.get("device")))
            and runtime.get("gpu") and runtime.get("warp_path"), "missing certified CUDA runtime")
    observed = (context or {}).get("observed_environment")
    if observed is not None:
        require(runtime["warp"] == observed["warp_version"]
                and runtime["gpu"] == observed["gpu_model"]
                and Path(runtime["warp_path"]).resolve() == Path(observed["warp_loaded_path"]).resolve()
                and report.get("blender_build") == observed["blender_build"]
                and report.get("python") == observed["python_version"],
                "report runtime differs from admitted environment")


def _broker(report, parent, files):
    broker, empty, live = (report.get(key, {}) for key in ("broker", "empty_generation", "live_adapter"))
    require(all(isinstance(item, dict) and item.get("status") == "VERIFIED" for item in (broker, empty, live)),
            "broker, zero-byte generation and live adapter cases required")
    require(integer(broker.get("worker_thread"), 1) and integer(broker.get("publication_thread"), 1)
            and broker["worker_thread"] != broker["publication_thread"], "worker collection unproven")
    require(broker.get("queued_stale_rejected") is True and broker.get("poisoned_recovery_checked") is True,
            "stale/recovery controls missing")
    require(integer(broker.get("peak_generations"), 1) and broker["peak_generations"] <= 2
            and integer(broker.get("peak_explicit_array_bytes"), 1)
            and integer(broker.get("two_facade_shared_bytes"), 1), "shared geometry accounting missing")
    receipts = broker.get("render_stream_retirement_results")
    require(isinstance(receipts, list) and receipts and all(type(value) is int and value == 0 for value in receipts),
            "render stream retirement not checked")
    require(all(type(empty.get(key)) is int and empty[key] == value for key, value in
                (("pending_bytes", 0), ("pending_generations", 1), ("final_generations", 0))),
            "zero-byte generation lifetime unproven")
    require(live.get("guard_negative_controls") == 3 and live.get("fluid_bulk_accesses") == []
            and type(live.get("render_stream_retirement_result")) is int
            and live["render_stream_retirement_result"] == 0, "live adapter controls incomplete")
    original(parent, broker, files, "originals", "sha256")
    original(parent, live, files, "originals", "sha256")


def _viewport(report, parent, files):
    require(bool(report.get("frontend_fixture")), "controlled frontend scope missing")
    frames = report.get("frames")
    require(isinstance(frames, list) and len(frames) == 2 and all(isinstance(row, dict) for row in frames),
            "two advancing GPU frames required")
    for index, row in enumerate(frames):
        publication = row.get("publication", {})
        require(isinstance(publication, dict) and publication.get("channel") == "GPU_FINAL"
                and integer(publication.get("generation"), 1), "GPU publication identity missing")
        require(all(integer(row.get(key), 1) for key in ("timeline_frame", "solver_frame", "state_revision"))
                and row.get("samples") == 4 and row.get("backend") and row.get("transport")
                and row.get("device_geometry_copies") == index + 1
                and row.get("publication_clock_order_verified") is True, "frame provenance incomplete")
        require(all(isinstance(row.get(key), list) and len(row[key]) == 2 and all(map(digest, row[key]))
                    for key in ("source_geometry_sha256", "evaluated_geometry_sha256"))
                and digest(row.get("pixels_sha256")), "geometry/image hashes missing")
        original(parent, row, files)
    require(all(frames[1][key] > frames[0][key] for key in ("timeline_frame", "solver_frame", "state_revision"))
            and frames[1]["publication"]["generation"] > frames[0]["publication"]["generation"]
            and frames[1]["pixels_sha256"] != frames[0]["pixels_sha256"]
            and frames[1]["source_geometry_sha256"] != frames[0]["source_geometry_sha256"]
            and frames[1].get("stale_gpu_publication_rejected_before_poll") is True,
            "GPU states did not advance with distinct geometry and images")
    final = report.get("final", {})
    require(isinstance(final, dict) and "RUNNING_MODAL" in final.get("operator_result", [])
            and final.get("event_order_verified") is True
            and final.get("render_info", {}).get("status") == "COMPLETE", "actual GUI Final incomplete")
    events = final.get("events", [])
    require(isinstance(events, list) and all(isinstance(row, dict) for row in events), "invalid Final events")
    ordered = [row for row in events if row.get("event") in FINAL_ORDER]
    require(tuple(row.get("event") for row in ordered) == FINAL_ORDER, "Final ownership event order differs")
    enter, retire, receipt, allocate, allocated, close, closed, leave = ordered
    require(integer(enter.get("thread"), 1) and enter.get("on_main") is False
            and all(row.get("on_main") is False and row.get("thread") == enter["thread"]
                    for row in (allocate, allocated, close, closed, leave))
            and retire.get("on_main") is True and receipt.get("on_main") is True
            and integer(retire.get("thread"), 1) and retire["thread"] == receipt.get("thread") != enter["thread"],
            "Final worker/main thread boundary unproven")
    require(final.get("viewport_before", {}).get("trace_pending") is True
            and retire.get("trace_pending") is False and retire.get("view_owned") is True
            and retire.get("aggregate_open") is True and integer(retire.get("reserved_bytes"), 1)
            and integer(retire.get("generation_count"), 1), "pending viewport drain and owned aggregate unproven")
    require(receipt.get("request_matches") is True and receipt.get("owners_retired") is True
            and all(type(receipt.get(key)) is int and receipt[key] == 0 for key in ("reserved_bytes", "generation_count"))
            and receipt.get("resources_remaining") is False and receipt.get("view_owned") is False,
            "Final retirement receipt is not identity-bound zero ownership")
    require(all(row.get("hold_active") is True and row.get("coordinator_blocked") is True
                for row in (retire, receipt, allocate, allocated, close, closed))
            and leave.get("hold_active") is False and leave.get("coordinator_blocked") is False
            and all(row.get("resources_remaining") is False for row in (allocate, allocated)),
            "Final device hold or allocation exclusion unproven")
    require(allocated.get("backend_type") == "AsyncCudaBackend" and closed.get("backend_closed") is True
            and type(closed.get("render_stream_retirement")) is int and closed["render_stream_retirement"] == 0
            and final.get("handoff_statistics_delta") == {"requests": 1, "serviced": 1, "timeouts": 0, "failures": 0}
            and sum(row.get("event") == "render_complete" for row in events) == 1
            and not any(row.get("event") == "render_cancel" for row in events), "Final completion/checked close unproven")
    values = final.get("pixel_range", [])
    require(final.get("image_size") == [128, 96] and digest(final.get("pixels_sha256"))
            and isinstance(values, list) and len(values) == 2
            and all(isinstance(value, (int, float)) and math.isfinite(value) for value in values)
            and values[1] > max(0, values[0]), "Final original has no finite nonconstant image evidence")
    original(parent, final, files)
    cleanup = report.get("cleanup", {})
    require(isinstance(cleanup, dict) and cleanup.get("viewport_closed") is True
            and cleanup.get("resources_remaining") is False and cleanup.get("hold_remaining") is False
            and cleanup.get("addon_unregistered") is True, "checked cleanup missing")


def validate_report(root, script, path, report, qualification_context=None, *, invocation=None):
    name = Path(script).name
    if name not in SOURCES and name not in {ASYNC_LIVE, ASYNC_VIEWPORT}:
        return {}
    files = _OriginalFiles()
    try:
        _identity(Path(root), name, report, qualification_context)
        if name in {ASYNC_LIVE, ASYNC_VIEWPORT}:
            policy = _functional_policy(name, Path(path), invocation)
            _functional(Path(root), name, report, Path(path).parent, files, policy)
        else:
            (_broker if name == BROKER else _viewport)(report, Path(path).parent, files)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        raise RuntimeError(f"FSPT evidence: malformed or missing report field: {exc}") from exc
    return dict(files)


def _number(value, minimum=0):
    return type(value) in (int, float) and math.isfinite(value) and value >= minimum


def _functional_policy(name, path, invocation):
    """Bind expanded functional minima to the actual controller invocation."""
    require(isinstance(invocation, (list, tuple)) and invocation
            and all(isinstance(value, str) for value in invocation),
            "expanded functional acceptance invocation is missing")
    arguments = invocation[1:] if invocation[0] == "--" else invocation
    require("--" not in arguments, "unexpected option terminator in functional invocation")
    protected = {"--json-out", "--deadline"}
    protected.update({"--lifecycle-cycles"} if name == ASYNC_VIEWPORT
                     else {"--states", "--soak-seconds", "--blend"})
    # argparse accepts equals forms and unambiguous abbreviations, and later
    # values override earlier ones. Qualification requires one canonical form
    # so the effective workload cannot differ from the retained invocation.
    for token in arguments:
        option = token.partition("=")[0]
        if option.startswith("--") and any(flag.startswith(option) for flag in protected):
            require(token in protected, "noncanonical functional invocation option: " + token)
    for flag in protected:
        require(arguments.count(flag) <= 1, "duplicate functional invocation option: " + flag)
        if flag in arguments:
            index = arguments.index(flag) + 1
            require(index < len(arguments) and not arguments[index].startswith("--"),
                    "missing invocation value for " + flag)

    def argument(flag):
        require(arguments.count(flag) == 1, "one explicit " + flag + " is required")
        return arguments[arguments.index(flag) + 1]

    require(Path(argument("--json-out")).resolve() == path.resolve(), "invoked report path differs")
    if name == ASYNC_VIEWPORT:
        cycles = int(argument("--lifecycle-cycles"))
        require(50 <= cycles <= 200, "expanded lifecycle invocation requires 50..200 cycles")
        return {"cycles": cycles}
    states, seconds = int(argument("--states")), float(argument("--soak-seconds"))
    require(240 <= states <= 600 and _number(seconds, 600) and seconds <= 600,
            "expanded Live invocation requires 240..600 states and a 600-second soak")
    return {"states": states, "soak_seconds": seconds, "blend": Path(argument("--blend")).resolve()}


def _functional(root, name, report, parent, files, policy):
    require(report.get("status") == "VERIFIED" and not report.get("error")
            and "key_mismatch" not in report and _number(report.get("elapsed_seconds"), 0.001),
            "functional report is incomplete or contains a rejection")
    helper = root / "tests/acceptance/blender_fspt_acceptance.py"
    field = "fixture_helper_sha256" if name == ASYNC_LIVE else "fixture_sha256"
    require(report.get(field) == sha(helper), "fixture helper identity differs")
    if name == ASYNC_VIEWPORT:
        _async_viewport(report, parent, files, policy)
        return
    require(report.get("reference_verifier_sha256") ==
            sha(root / "tests/acceptance/blender_fspt_live_acceptance.py"),
            "reference verifier identity differs")
    require(isinstance(report.get("performance_scope"), str) and report["performance_scope"],
            "functional performance scope is missing")
    blend = policy["blend"]
    require(Path(report.get("input_blend", "")).resolve() == blend
            and blend.is_file() and not blend.is_symlink()
            and report.get("input_blend_sha256") == sha(blend), "invoked input blend identity differs")
    files[str(blend)] = report["input_blend_sha256"]
    original(parent, report, files, "prepared_blend", "prepared_blend_sha256")
    _async_live(report, parent, files, policy)


def _async_frame(info, device):
    require(isinstance(info, dict) and info.get("status") == "COMPLETE"
            and info.get("backend") == "warp-cuda-async-v1"
            and info.get("transport") == "host-pinned-rgba32f"
            and info.get("device") == device and integer(info.get("samples"), 1),
            "completed evaluated async image evidence missing")
    key = info.get("key")
    require(isinstance(key, list) and len(key) == 6 and all(map(digest, key[:2]))
            and all(integer(value, 1) for value in key[2:5]) and integer(key[5])
            and info.get("width") == key[2] and info.get("height") == key[3],
            "complete immutable rendered key missing")
    return key


def _live_row(row, parent, files, device, *, playing):
    require(isinstance(row, dict) and row.get("source") == "LIVE"
            and row.get("channel") == "EVALUATED_MESH" and row.get("animation_playing") is playing
            and row.get("presentation_status") in {"CURRENT", "RETAINED"},
            "evaluated live playback observation missing")
    for field in ("timeline_frame", "source_timeline_frame", "solver_frame", "state_revision",
                  "generation", "epoch", "scene_token", "evaluated_vertex_count", "evaluated_triangle_count"):
        require(integer(row.get(field), 1), "invalid live observation " + field)
    info, audit = row.get("telemetry"), row.get("capture_audit")
    key = _async_frame(info, device)
    sources = info.get("sources")
    require(isinstance(sources, list) and len(sources) == 1 and isinstance(sources[0], dict)
            and all(sources[0].get(field) == row.get(field) for field in (
                "scene_token", "owner_token", "epoch", "channel", "generation", "source",
                "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision"))
            and info.get("scene_frame") == row["timeline_frame"], "rendered source identity differs")
    require(isinstance(row.get("owner_token"), list) and len(row["owner_token"]) == 2
            and digest(row.get("geometry_sha256")) and digest(row.get("image_sha256"))
            and row.get("rendered_surface_sha256") == row["geometry_sha256"]
            and isinstance(audit, dict) and audit.get("snapshot_digest") == key[0]
            and audit.get("geometry_sha256") == row["geometry_sha256"]
            and all(audit.get(a) == row[b] for a, b in (
                ("source_generation", "generation"), ("source_epoch", "epoch"),
                ("source_scene", "scene_token"), ("evaluated_vertex_count", "evaluated_vertex_count"),
                ("evaluated_triangle_count", "evaluated_triangle_count"))),
            "independent captured geometry/image join differs")
    original(parent, row, files, "raw_pixels", "raw_pixels_sha256")
    if "screenshot" in row:
        original(parent, row, files, "screenshot", "screenshot_sha256")
    return key


def _advance(prior, row):
    require(all(row[field] == prior[field] for field in ("epoch", "scene_token", "owner_token"))
            and all(row[field] > prior[field] for field in
                    ("timeline_frame", "solver_frame", "state_revision", "generation"))
            and row["telemetry"]["key"][1:] == prior["telemetry"]["key"][1:],
            "live states did not advance with a fixed rendered request")


def _async_live(report, parent, files, policy):
    count, seconds = policy["states"], policy["soak_seconds"]
    require(type(report.get("requested_states")) is int and report["requested_states"] == count
            and _number(report.get("requested_soak_seconds"))
            and report["requested_soak_seconds"] == seconds, "reported Live request differs from invocation")
    viewport, frames = report.get("viewport", {}), report.get("frames")
    require(isinstance(viewport, dict) and viewport.get("route") == "EVALUATED_MESH"
            and integer(viewport.get("live_samples"), 1) and integer(viewport.get("paused_samples"), 1),
            "evaluated functional profile missing")
    require(isinstance(frames, list) and len(frames) == count, "invoked fresh-state count not completed")
    device = report["runtime"]["device"]
    for index, row in enumerate(frames):
        key = _live_row(row, parent, files, device, playing=True)
        require(key[4:] == [viewport.get("max_bounces"), viewport.get("seed")]
                and row["telemetry"]["samples"] >= viewport["live_samples"], "Live trace profile differs")
        if index:
            _advance(frames[index - 1], row)
            require(_number(row.get("image_mean_abs_delta")) and row["image_mean_abs_delta"] > 1e-6,
                    "fresh-state image change missing")
    require(len({row["geometry_sha256"] for row in frames}) == count
            and len({row["image_sha256"] for row in frames}) == count, "fresh states reused geometry or images")
    require(integer(report.get("capture_audit_count"), count)
            and integer(report.get("draw_observer", {}).get("matched"), count)
            and all(integer(report.get("async_boundary_calls", {}).get(field), count)
                    for field in ("submit", "collect")), "capture/draw/backend observations are incomplete")
    _live_controls(report, parent, files)
    soak = report.get("soak", {})
    require(isinstance(soak, dict) and soak.get("status") == "VERIFIED"
            and _number(soak.get("elapsed_seconds"), seconds)
            and integer(soak.get("new_states"), 2) and integer(soak.get("changed_images"), 1)
            and soak["changed_images"] < soak["new_states"]
            and integer(soak.get("maximum_image_capacity"), 1), "completed changing 600-second soak missing")
    require(report["elapsed_seconds"] >= soak["elapsed_seconds"],
            "total elapsed duration is shorter than the completed soak")
    samples = soak.get("samples")
    require(isinstance(samples, list) and 2 <= len(samples) <= soak["new_states"],
            "retained soak observations missing")
    for index, row in enumerate(samples):
        _live_row(row, parent, files, device, playing=True)
        if index:
            _advance(samples[index - 1], row)


def _live_controls(report, parent, files):
    controls, device = report.get("controls", {}), report["runtime"]["device"]
    require(isinstance(controls, dict), "live controls missing")
    domain = controls.get("domain_ownership", {})
    require(domain.get("domain_geometry_omitted") is True and domain.get("ordinary_geometry_retained") is True,
            "domain/ordinary geometry contrast missing")
    baseline, refined = controls.get("paused_baseline"), controls.get("pause_refine")
    _live_row(baseline, parent, files, device, playing=False)
    _live_row(refined, parent, files, device, playing=False)
    require(all(refined[field] == baseline[field] for field in (
                "timeline_frame", "solver_frame", "state_revision", "epoch", "generation", "geometry_sha256"))
            and refined["telemetry"]["key"] == baseline["telemetry"]["key"]
            and refined["telemetry"]["samples"] >= report["viewport"]["paused_samples"]
            and refined["telemetry"]["draw_count"] > baseline["telemetry"]["draw_count"]
            and refined["image_sha256"] != baseline["image_sha256"] and "screenshot" in refined,
            "paused refinement changed its source or lacks progressive output")
    frozen = controls.get("freeze", {})
    prior, observed = frozen.get("prior"), frozen.get("observed")
    _live_row(prior, parent, files, device, playing=False)
    _live_row(observed, parent, files, device, playing=True)
    _advance(prior, observed)
    suppressed = frozen.get("suppressed_payload_geometry_sha256")
    require(integer(frozen.get("fault_hits"), 1) and frozen.get("rejected")
            and isinstance(suppressed, list) and len(suppressed) == frozen["fault_hits"]
            and all(map(digest, suppressed))
            and all(value != prior["geometry_sha256"] for value in suppressed)
            and observed["geometry_sha256"] == prior["geometry_sha256"]
            and observed["image_sha256"] == prior["image_sha256"], "frozen-surface negative control missing")
    mutation, sync = controls.get("mutation_cadence", {}), controls.get("sync_warning", {})
    require(mutation.get("failed") == mutation.get("skip") == "ERROR"
            and integer(mutation.get("cadence"), 2) and integer(mutation.get("prior_generation"), 1)
            and integer(mutation.get("recovered_generation"), mutation["prior_generation"] + 1)
            and all(digest(mutation.get(field)) for field in ("previous_geometry", "mutated_geometry"))
            and mutation["previous_geometry"] != mutation["mutated_geometry"],
            "mutation/cadence quarantine and recovery missing")
    require(bool(sync.get("warning")) and integer(sync.get("attempt"), 1)
            and integer(sync.get("generation"), 1) and integer(sync.get("solver_frame"), 1)
            and sync["solver_frame"] == mutation.get("solver_frame"), "sync-warning control missing")
    reset = controls.get("reset", {})
    require(reset.get("prior") == report["frames"][0], "reset baseline differs from accepted state")
    reset_row = reset.get("observed")
    _live_row(reset_row, parent, files, device, playing=False)
    require(reset_row["epoch"] != reset["prior"]["epoch"]
            and reset_row["timeline_frame"] == reset["prior"]["timeline_frame"]
            and reset_row["telemetry"]["key"] != reset["prior"]["telemetry"]["key"],
            "reset reused a prior source or image")
    reopened = controls.get("reopen", {})
    _live_row(reopened.get("observed"), parent, files, device, playing=True)
    require(integer(reopened.get("particle_count"), 1)
            and any(reopened["observed"][field] != reset_row[field] for field in ("epoch", "scene_token")),
            "reopen did not establish a new live source")
    transitions = controls.get("pause_transitions")
    require(isinstance(transitions, list) and transitions
            and all(isinstance(row, dict) and row.get("playing_before") is True
                    and row.get("playing_after") is False
                    and integer(row.get("frame_before"), 1) and row["frame_before"] == row.get("frame_after")
                    for row in transitions), "pause transition controls missing")


def _async_viewport(report, parent, files, policy):
    count, device = policy["cycles"], report["runtime"]["device"]
    cycles, retirements = report.get("cycles"), report.get("stream_retirements")
    require(type(report.get("completed_cycles")) is int and report["completed_cycles"] == count
            and isinstance(cycles, list) and len(cycles) == count, "invoked lifecycle cycles not completed")
    require(isinstance(retirements, list) and len(retirements) >= count * 2 + 1
            and all(isinstance(row, dict) and type(row.get("result")) is int and row["result"] == 0
                    and row.get("device") == device for row in retirements),
            "successful stream retirements missing")
    previous = 0
    for number, row in enumerate(cycles, 1):
        require(isinstance(row, dict) and type(row.get("cycle")) is int and row["cycle"] == number
                and integer(row.get("retired_backends"), 1)
                and integer(row.get("stream_retirements"), previous + row["retired_backends"])
                and row["stream_retirements"] <= len(retirements), "contiguous lifecycle retirement proof missing")
        previous = row["stream_retirements"]
    require(type(report.get("maximum_pending_jobs")) is int and report["maximum_pending_jobs"] == 1
            and integer(report.get("maximum_active_backends"), 1)
            and integer(report.get("maximum_combined_image_capacity"), 1),
            "single pending job/resource observations missing")
    calls = report.get("calls", {})
    require(all(integer(calls.get(name), 1) for name in ("submit", "collect", "draw", "update", "extract", "final"))
            and integer(calls.get("close"), len(retirements)), "native callback/retirement observations missing")
    stages = report.get("stages", {})
    views = {}
    for label, expected in (("initial", 1), ("two_views", 2), ("world_reassignment", 2),
                            ("after_final", 2), ("last_cycle", 2)):
        stage = stages.get(label, {})
        rows, sizes = stage.get("views"), stage.get("sizes")
        require(isinstance(rows, list) and len(rows) == expected
                and isinstance(sizes, list) and len(sizes) == expected
                and all(isinstance(size, list) and len(size) == 2 and all(integer(n, 1) for n in size)
                        for size in sizes), "required native view stage missing: " + label)
        views[label] = rows
        for row in rows:
            _async_frame(row, device)
            require(integer(row.get("region_id"), 1) and digest(row.get("content_sha256")),
                    "view identity/image digest missing")
            original(parent, row, files, "pixels", "pixels_sha256")
        require(len({row["region_id"] for row in rows}) == expected, "view stage duplicated a region")
        original(parent, stage, files, "screenshot", "screenshot_sha256")
    history = views["initial"][0].get("sample_observations")
    require(isinstance(history, list) and all(isinstance(row, dict) and integer(row.get("samples"), 1)
                                             for row in history)
            and len({row["samples"] for row in history}) >= 2, "progressive image observations missing")
    split = stages["two_views"]
    require(len({row["key"][1] for row in views["two_views"]}) == 2
            and len({row["content_sha256"] for row in views["two_views"]}) == 2
            and _number(split.get("common_grid_rgb_mean_absolute_delta"))
            and split["common_grid_rgb_mean_absolute_delta"] > 0.001
            and all(size[0] < stages["initial"]["sizes"][0][0] for size in split["sizes"]),
            "physical resize/distinct view control missing")
    deltas = stages["world_reassignment"].get("mean_absolute_deltas")
    before = {row["region_id"]: row for row in views["two_views"]}
    require(isinstance(deltas, dict) and set(deltas) == {str(row["region_id"]) for row in views["world_reassignment"]}
            and all(_number(value) and value > 0.001 for value in deltas.values())
            and all(row["region_id"] in before and row["key"] != before[row["region_id"]]["key"]
                    for row in views["world_reassignment"]), "world replacement image control missing")
    admission = report.get("final_admission", {})
    require(integer(admission.get("pending_before"), 1)
            and integer(admission.get("viewport_owned_waits"), admission["pending_before"])
            and integer(admission.get("owned_waits"), admission["viewport_owned_waits"]),
            "Final did not drain observed pending viewport work")
    final = report.get("renders", {}).get("final-with-pending-view")
    _async_frame(final, device)
    original(parent, final, files, "exr", "exr_sha256")
    original(parent, final, files, "png", "png_sha256")
