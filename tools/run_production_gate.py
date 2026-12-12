#!/usr/bin/env python3
"""Run the production verification gate for master-touching changes.

This script is intentionally strict: it checks repo hygiene, runs the CUDA/Warp
solver tests through Blender's bundled Python, and proves live viewport playback
advances at least two frames in Blender background mode. It also checks the
canonical demo analysis and saved-demo blend surfaces.

Control surface
---------------
- Default: headless/background validation only, ending in HEADLESS-GATE-PASS.
- --include-gui or FLUIDSIM_FULL_GUI_ACCEPTANCE=1: also runs the interactive
  GUI acceptance lane, ending in FULL-PRODUCTION-GATE-PASS.
- Performance budget reuse (default): a demo's completed, retained trials can
  be reused only while its authored inputs, the verifier and the observed
  runtime match. Verifier changes require remeasurement; equivalent rebuilt
  demo bytes require explicit semantic proof. Prior receipts stay immutable.
  The manifest records each demo's measured commit.
- --reuse-budget: fail rather than time any demo. --measure-budget: time all.
- --quick: fast tier for localized changes (QUICK-GATE-PASS). Skips the demo
  rebuild/analysis, GUI lanes and performance budget; never release evidence.
- Background acceptance scripts share one Blender session
  (tools/gate/run_blender_batch.py); any script that does not pass there is
  rerun alone, and that run decides. Independent Python checks run in
  parallel. Every step prints its wall time, summarised at the end and in
  artifacts/gate_timing.json.
- BLENDER_EXE, BLENDER_PY, and PYTEST_PATH override runtime resolution.
- BLENDER_SHA256, BLENDER_PROVENANCE and FLUIDSIM_WARP_WHEEL provide the
  reviewed distribution and retained locked wheel required for observed admission.
- Warp comes from PYTHONPATH. Every lane runs with PYTHONNOUSERSITE=1 and
  Blender lanes pass --python-use-system-env (Blender 5.2 ignores PYTHONPATH
  and the user site otherwise), so a stray user-site Warp can never shadow the
  certified one. The gate refuses to start unless Blender's Python imports
  exactly version.py's CERTIFIED_WARP_VERSION.
- Blender lanes use private absolute configuration, scripts, extensions,
  datafiles and cache paths. Windows uses a short, uniquely created temporary
  profile; its path is retained in the invocation's private_profile.json. Other
  platforms keep the profile under the invocation directory. Caller profile
  and Python home/startup overrides cannot redirect qualification.

Debug surface
-------------
The gate always prints timestamp, git head, dirty state, tracked ignored-file
state, resolved Blender paths, and whether GUI acceptance is included.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if os.name == "nt":
    DEFAULT_BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
    DEFAULT_BLENDER_PY = r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
else:
    DEFAULT_BLENDER_EXE = "/mnt/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
    DEFAULT_BLENDER_PY = "/mnt/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
DEFAULT_PYTEST_PATH = ""
BLENDER_FAILURE_MARKERS = (
    "Traceback (most recent call last):",
    "CACHE-EXPORT-PIPELINE-FAIL",
    "MEMORY-SAFETY-GATE-FAIL",
    "ALLOCATION-ACCOUNTING-ACCEPTANCE-FAIL",
    "CUDA-ALLOCATION-CONTROLS-FAIL",
    "HANDLER-PERSISTENCE-GATE-FAIL",
    "VIEWPORT-2FRAME-GATE-FAIL",
    "BACKGROUND-ACCEPTANCE-FAIL",
    "ATTRIBUTE-VIZ-ACCEPTANCE-FAIL",
    "MESH-SOURCE-ACCEPTANCE-FAIL",
    "FORCE-REGION-ACCEPTANCE-FAIL",
    "PHASE4-LIVE-INTERACTION-FAIL",
    "SIMULATION-ADMISSION-ACCEPTANCE-FAIL",
    "GUI-ACCEPTANCE-FAIL",
    "GUI-PLAYBACK-PROBE-FAIL",
    "DEMO-BLEND-CHECK-FAIL",
    "CACHE-V3-STAMP-ACCEPTANCE-FAIL",
)
CANONICAL_DEMO_SCENES = (
    "dam_break",
    "crown_splash",
)
GATE_MANIFEST = ROOT / "artifacts" / "production_gate_manifest.json"
# --factory-startup Blender treats every installed extension as disabled, and its
# wheel sync deletes their wheels (Warp included) from the user profile's
# extensions/.local. Blender lanes therefore get this private extensions dir.
GATE_BLENDER_USER_EXTENSIONS = ROOT / "artifacts" / "gate_blender_user_extensions"
# Background Blender acceptance scripts that take no arguments: (script, marker).
BACKGROUND_ACCEPTANCE = (
    ("tests/acceptance/blender_fspt_preflight.py", "FSPT-PREFLIGHT-PASS"),
    ("tests/acceptance/blender_fspt_acceptance.py", "FSPT-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_fspt_edge_acceptance.py", "FSPT-EDGE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_append_migration_acceptance.py", "APPEND-MIGRATION-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_vdb_production_bake_acceptance.py", "VDB-PRODUCTION-BAKE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_cache_vdb_export_acceptance.py", "CACHE-VDB-EXPORT-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_cache_export_pipeline.py", "CACHE-EXPORT-PIPELINE-PASS"),
    ("tests/acceptance/blender_memory_safety_gate.py", "MEMORY-SAFETY-GATE-PASS"),
    ("tests/acceptance/blender_handler_persistence_gate.py", "HANDLER-PERSISTENCE-GATE-PASS"),
    ("tests/acceptance/blender_viewport_2frame_gate.py", "VIEWPORT-2FRAME-GATE-PASS"),
    ("tests/acceptance/blender_background_acceptance.py", "BACKGROUND-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_pre_bridge_file_acceptance.py", "PRE-BRIDGE-FILE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_attribute_viz_acceptance.py", "ATTRIBUTE-VIZ-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_mesh_source_acceptance.py", "MESH-SOURCE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_force_region_acceptance.py", "FORCE-REGION-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_phase4_live_interaction_acceptance.py", "PHASE4-LIVE-INTERACTION-PASS"),
    ("tests/acceptance/blender_simulation_admission_acceptance.py", "SIMULATION-ADMISSION-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_closed_domain_stability_acceptance.py", "CLOSED-DOMAIN-STABILITY-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_custom_effects_acceptance.py", "CUSTOM-EFFECTS-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_chromatic_vortex_containment_acceptance.py",
     "CHROMATIC-VORTEX-CONTAINMENT-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_color_mixing_runtime_acceptance.py", "COLOR-MIXING-RUNTIME-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_alembic_export_acceptance.py", "ALEMBIC_EXPORT_OK"),
    ("tests/acceptance/blender_usd_export_acceptance.py", "USD_EXPORT_OK"),
    ("tests/acceptance/blender_export_live_session_acceptance.py", "EXPORT_LIVE_SESSION_OK"),
    ("tests/acceptance/blender_color_mixing_ui_acceptance.py", "COLOR-MIXING-UI-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_mixed_source_batch_acceptance.py", "MIXED-SOURCE-BATCH-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_quick_setup_idempotence.py", "QUICK-SETUP-IDEMPOTENCE-PASS"),
    ("tests/acceptance/blender_source_sampling_acceptance.py", "SOURCE-SAMPLING-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_tooltip_acceptance.py", "TOOLTIP-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_topology_transaction_acceptance.py", "TOPOLOGY-TRANSACTION-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_whitewater_truth_acceptance.py", "WHITEWATER-TRUTH-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_animated_cache_playback_acceptance.py",
     "ANIMATED-CACHE-PLAYBACK-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_animated_effect_bake_acceptance.py",
     "ANIMATED-EFFECT-BAKE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_deforming_collider_bake_acceptance.py",
     "DEFORMING-COLLIDER-BAKE-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_headless_bake_cli_acceptance.py",
     "HEADLESS-BAKE-CLI-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_demo_gallery_acceptance.py", "DEMO-GALLERY-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_cache_v3_stamp_acceptance.py", "CACHE-V3-STAMP-ACCEPTANCE-PASS"),
    ("tests/acceptance/blender_rigid_publication_acceptance.py", "RIGID_PUBLICATION_OK"),
    ("tests/acceptance/blender_collider_body_type_acceptance.py", "COLLIDER_BODY_TYPE_OK"),
    ("tests/acceptance/blender_static_collider_bake_acceptance.py",
     "STATIC-COLLIDER-BAKE-ACCEPTANCE-PASS"),
)
# Acceptance scripts that take --json-out: (label, script, report path, marker).
REPORT_ACCEPTANCE = (
    ("FSPT asynchronous CUDA backend", "tests/acceptance/blender_fspt_async_acceptance.py",
     "artifacts/fspt_async_acceptance.json", "FSPT-ASYNC-BACKEND-PASS"),
    ("FSPT final device surface", "tests/acceptance/blender_fspt_device_surface_acceptance.py",
     "artifacts/fspt_device_surface_acceptance.json", "FSPT-DEVICE-SURFACE-PASS"),
    ("FSPT bounded device surface pool", "tests/acceptance/blender_fspt_surface_pool_acceptance.py",
     "artifacts/fspt_surface_pool_acceptance.json", "FSPT-SURFACE-POOL-PASS"),
    ("FSPT device geometry consumer", "tests/acceptance/blender_fspt_device_consumer_acceptance.py",
     "artifacts/fspt_device_consumer_acceptance.json", "FSPT-DEVICE-CONSUMER-PASS"),
    ("FSPT demand-driven device producer", "tests/acceptance/blender_fspt_device_bridge_acceptance.py",
     "artifacts/fspt_device_bridge_acceptance.json", "FSPT-DEVICE-BRIDGE-PASS"),
    ("FSPT viewport route broker and worker ownership", "tests/acceptance/blender_fspt_viewport_backend_acceptance.py",
     "artifacts/fspt_viewport_backend_acceptance.json", "FSPT-VIEWPORT-BACKEND-PASS"),
    ("FSPT aggregate geometry reuse", "tests/acceptance/blender_fspt_persistent_assets.py",
     "artifacts/fspt_persistent_assets.json", "FSPT-PERSISTENT-ASSETS-PASS"),
    ("FSPT solver completion clock", "tests/acceptance/blender_fspt_state_clock_acceptance.py",
     "artifacts/fspt_state_clock_acceptance.json", "FSPT-STATE-CLOCK-PASS"),
    ("paused cache output acceptance", "tests/acceptance/blender_paused_cache_output_acceptance.py",
     "artifacts/paused_cache_output_acceptance.json", "PAUSED-CACHE-OUTPUT-ACCEPTANCE-PASS"),
    ("allocation accounting acceptance", "tests/acceptance/blender_allocation_accounting_acceptance.py",
     "artifacts/allocation_accounting_acceptance.json", "ALLOCATION-ACCOUNTING-ACCEPTANCE-PASS"),
    ("allocation accounting failure controls", "tests/acceptance/blender_allocation_accounting_controls.py",
     "artifacts/allocation_accounting_controls.json", "CUDA-ALLOCATION-CONTROLS-PASS"),
    ("Phase 3 source UI acceptance", "tests/acceptance/blender_phase3_source_ui_acceptance.py",
     "artifacts/phase3_source_ui_acceptance.json", "PHASE3-SOURCE-UI-ACCEPTANCE-PASS"),
    ("source capacity planner acceptance", "tests/acceptance/blender_capacity_planner_acceptance.py",
     "artifacts/capacity_planner_acceptance.json", "CAPACITY-PLANNER-ACCEPTANCE-PASS"),
)
# Source acceptance scripts that write a JSON report: (capability, marker).
SOURCE_REPORT_ACCEPTANCE = (
    ("source_region", "SOURCE-REGION-ACCEPTANCE-PASS"),
    ("point_source", "POINT-SOURCE-ACCEPTANCE-PASS"),
    ("source_lifecycle", "SOURCE-LIFECYCLE-ACCEPTANCE-PASS"),
    ("animated_source", "ANIMATED-SOURCE-ACCEPTANCE-PASS"),
    ("volume_source", "VOLUME-SOURCE-ACCEPTANCE-PASS"),
)
# tests/acceptance/blender_*.py scripts this gate deliberately does not run, with why.
# tests/gate/test_production_gate_coverage.py requires every script to be run here
# or listed here, so a new acceptance script cannot silently go unrun.
MANUAL_BLENDER_PROBES = {
    "tests/acceptance/blender_fspt_live_acceptance.py": (
        "Retained strict draw-current oracle for the synchronous reference renderer. "
        "The gated asynchronous live verifier inherits its content/fault/reset controls "
        "and joins independent capture-time geometry to the actual presented snapshot."),
    "tests/acceptance/blender_fspt_p0_runtime_acceptance.py": (
        "P0 feasibility runs in a separately admitted real graphics window with "
        "an explicitly built and hash-bound optional OptiX probe. It records API, "
        "ABI and transport capabilities; it is not a product backend release gate."),
    "tests/acceptance/blender_saved_preview_acceptance.py": (
        "Requires an installed candidate, exact archive/source identity, a private "
        "profile and separate produce/reopen processes for both render selections; "
        "run both cases with tools/gate/run_saved_preview_installed_probe.ps1 "
        "under an exclusive lease using the same private profile."),
    "tests/acceptance/blender_frozen_production_acceptance.py":
        "run through tools/gate/run_frozen_input_acceptance.py for six fresh CUDA processes; structural checks and numerical diagnostics remain unqualified until continuation tolerances are approved",
    "tests/acceptance/blender_gpu_particle_preview_acceptance.py": (
        "Optional native SDK/PRK lane requires exact private dependency pins and "
        "an exclusive foreground GPU window; run lifecycle/count/framebuffer checks "
        "on the current Warp1.19 candidate before qualifying this feature."),
    "tests/acceptance/blender_installer_preferences_acceptance.py": (
        "Foreground Preferences draw in an isolated installed-extension profile; "
        "run missing-Warp and certified-runtime lanes and require passed=true in "
        "the JSON report (process exit alone does not establish acceptance)."),
    "tests/acceptance/blender_pr41_safety_acceptance.py": (
        "Standalone RNA deletion/recreation and save/reopen stress probe; run in "
        "an isolated factory-startup process, not the shared acceptance batch."),
    "tests/acceptance/blender_frozen_input_resume_acceptance.py":
        "two-process host-staging diagnostic requires --phase and retained --state-root; it does not replace mandatory real Production Bake CUDA Resume/Re-bake qualification",
    "tests/acceptance/blender_41_ui_acceptance.py":
        "focused foreground UI review via launch_profile_safe_addon_review.py; requires a designated domain and profile-safe temporary add-on",
    "tests/acceptance/blender_deck_gizmo_realtime_acceptance.py":
        "needs a real GUI window and --enable-event-simulate; drags every Deck gizmo live",
    "tests/acceptance/blender_deck_defects_acceptance.py":
        "needs a real GUI window and --enable-event-simulate; checks the Liquid Deck defect fixes live, including a real modal bake (also grep its log for Traceback)",
    "tests/acceptance/blender_leaf_growth_acceptance.py":
        "CUDA, minutes long: steps a demo twice (a control and a run whose Leaf Capacity must grow mid-run); run by hand with FLUIDSIM_LEAF_GROWTH_BLEND and, to reproduce a Final-quality overflow, FLUIDSIM_LEAF_GROWTH_QUALITY=FINAL; expect LEAF-GROWTH-ACCEPTANCE-PASS",
    "tests/acceptance/blender_vdb_writer_acceptance.py":
        "lane I spike: pure writer needs no add-on; run headless on demand (prints VDB_WRITER_OK)",
    "tests/acceptance/blender_resolution_divisions_acceptance.py":
        "headless, no GPU; prints RESOLUTION_DIVISIONS_OK (lane G, run by hand until the gate lists it)",
    "tests/acceptance/blender_artist_bake_deleted_scene_acceptance.py":
        "needs a real GUI modal bake; exits silently in --background",
    "tests/acceptance/blender_load_during_bake_acceptance.py":
        "needs a real GUI modal bake; self-driving: run without --background (B29)",
    "tests/acceptance/blender_artist_bake_gui_acceptance.py":
        "timer-driven GUI probe: call start(report_path) in a GUI session",
    "tests/acceptance/blender_artist_context_consent_acceptance.py":
        "needs real editor contexts and simulated ESC/RET events in a GUI session",
    "tests/acceptance/blender_artist_workflow_acceptance.py":
        "GUI timeline probe: call start(report_path) in a GUI session",
    "tests/acceptance/blender_custom_effect_example_scenes_acceptance.py":
        "plays back all 12 custom-effect example scenes; run manually after tools/release/build_custom_effect_example_scenes.py",
    "tests/acceptance/blender_effect_add_invoke_acceptance.py":
        "needs the interactive Add Effect search popup",
    "tests/acceptance/blender_particle_autogrowth_live_review.py":
        "profile-safe live review via tools/gate/launch_profile_safe_addon_review.py; leaves the GUI open",
    "tests/acceptance/blender_phase1_source_ui_acceptance.py":
        "profile-safe interactive review via tools/gate/launch_profile_safe_addon_review.py",
    "tests/acceptance/blender_phase3_profile_safe_review.py":
        "profile-safe visible review via tools/gate/launch_profile_safe_addon_review.py",
    "tests/acceptance/blender_performance_playback_benchmark.py":
        "separate foreground handler/visibility evidence; the mandatory saved-demo budget runs via tools/benchmark_versions.py",
    "tests/acceptance/blender_settings_split_3_0_acceptance.py":
        "dumps shipped scenes' domain settings to JSON for base/branch comparison; needs an output path argument",
}
RELEASE_WARP_VALIDATORS = ("phase4", "phase5", "custom_effects")
# tools/release/validate_{check}_blender.py: (check, inputs, success marker).
# Inputs name the optional arguments a validator takes. Before 2.0 nothing ran
# these, and five of six had silently broken against the 1.1 settings split.
RELEASE_PASSED = '"status": "passed"'
RELEASE_BLENDER_VALIDATORS = (
    ("phase3", ("work_dir",), RELEASE_PASSED),
    ("phase4", ("work_dir",), RELEASE_PASSED),
    ("phase5", ("work_dir", "warp_root"), RELEASE_PASSED),
    ("properties_ui", ("work_dir", "warp_root"), "FLUIDSIM_PROPERTIES_UI_VALIDATION_OK"),
    ("custom_effects", ("work_dir", "warp_root", "examples", "cuda"),
     "FLUIDSIM_CUSTOM_EFFECTS_BLENDER_VALIDATED"),
    ("examples", ("examples",), "FLUIDSIM_EXAMPLES_VALIDATED"),
)


def _warp_root(python, env=None):
    """Return the directory the given interpreter imports Warp from."""
    return subprocess.run(
        [python, "-c",
         "import pathlib, warp; print(pathlib.Path(warp.__file__).parents[1])"],
        cwd=ROOT, env=env, check=True, stdout=subprocess.PIPE, text=True,
    ).stdout.strip()


def _warp_version(python, env=None):
    """Return the Warp version the given interpreter imports."""
    return subprocess.run(
        [python, "-c", "import warp; print(warp.__version__)"],
        cwd=ROOT, env=env, check=True, stdout=subprocess.PIPE, text=True,
    ).stdout.strip()


def _check_certified_warp(python, env):
    """Refuse to gate against anything but the certified Warp build."""
    expected = _version_constant("CERTIFIED_WARP_VERSION")
    found = _warp_version(python, env)
    root = _warp_root(python, env)
    print(f"warp: {found} from {root}")
    if found != expected:
        print(f"Gate requires certified Warp {expected}; {python} imports {found} "
              f"from {root}. Put the certified Warp on PYTHONPATH.")
        raise SystemExit(1)
    return root


def _profile_directory(*, windows=None):
    if windows is None:
        windows = os.name == "nt"
    if windows:
        # Blender's Python importer does not reliably handle deeply nested
        # snapshot modules beyond MAX_PATH, even if the parent Python can copy
        # them. Keep all state private without nesting it under a long checkout.
        return Path(tempfile.mkdtemp(prefix="fsq-")).resolve()
    return (_RUN_DIRECTORY or ROOT / 'artifacts' / 'gate') / 'blender-profile'


def _env():
    from tools.gate import qualification as q
    from tools.release.build_extension import _blender_process_environment
    profile = _profile_directory()
    if _RUN_DIRECTORY is not None:
        q.atomic_json(_RUN_DIRECTORY / "private_profile.json", {"profile_directory": str(profile)})
    env = _blender_process_environment(os.environ, profile_dir=profile, allow_source_imports=True)
    for key in ('BLENDER_USER_RESOURCES', 'PYTHONHOME', 'PYTHONSTARTUP'):
        env.pop(key, None)
    # Pin the certified runtime whenever this machine has one. Pytest activates
    # that selection; leaving it unset when the caller already set PYTHONPATH
    # makes the default 1.20 runtime win while certification still accepts the
    # caller's 1.19. The caller's import path is kept. With none, the certified
    # copy supplies it.
    from tools.runtime import warp_runtime
    certified = _version_constant("CERTIFIED_WARP_VERSION")
    has_runtime = bool(
        env.get(warp_runtime.DIR_ENV) or warp_runtime.runtime_root(env).is_dir())
    if has_runtime:
        try:
            runtime = warp_runtime.resolve(certified, env)
        except warp_runtime.WarpRuntimeError as error:
            # The pytest fixtures activate a configured shared runtime even when
            # PYTHONPATH is set. Reject an incomplete installation at admission.
            raise SystemExit(f"The production gate requires a complete certified shared runtime. {error}") from None
        env[warp_runtime.VERSION_ENV] = runtime.version
        if not env.get("PYTHONPATH"):
            env["PYTHONPATH"] = str(runtime.site)
    extra = env.get("PYTEST_PATH", DEFAULT_PYTEST_PATH)
    if extra:
        existing = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = extra if not existing else extra + os.pathsep + existing
    # A user-site Warp must never shadow the certified one on PYTHONPATH.
    env["PYTHONNOUSERSITE"] = "1"
    return env


def _blender(blender_exe, *args):
    """Blender command line that honours the gate's PYTHONPATH and PYTHON* env."""
    return [blender_exe, "--python-use-system-env", *args]


def _release_blender_validator_command(blender_exe, check, inputs, warp_root):
    """Blender command line for one tools/release/validate_{check}_blender.py."""
    out = ROOT / "artifacts" / "release_validation"
    optional = {
        "work_dir": ("--work-dir", str(out / f"{check}-blender-work")),
        "warp_root": ("--expected-warp-root", str(warp_root)),
        "examples": ("--examples", str(ROOT / "fluidSim_warp_blender51" / "resources" / "examples")),
        "cuda": ("--device", "cuda:0"),
    }
    return _blender(
        blender_exe, "--background", "--factory-startup", "--python-exit-code", "1",
        "--python", f"tools/release/validate_{check}_blender.py", "--",
        "--module", "fluidSim_warp_blender51",
        "--report-json", str(out / f"{check}-blender-validation.json"),
        *(arg for name in inputs for arg in optional[name]),
    )


def _release_env(env):
    """The validators import the add-on by name, so the repo root must be importable."""
    release_env = env.copy()
    existing = release_env.get("PYTHONPATH", "")
    release_env["PYTHONPATH"] = str(ROOT) if not existing else existing + os.pathsep + str(ROOT)
    return release_env


def _is_fspt_acceptance(script):
    return Path(script).name.startswith("blender_fspt_")


def _fspt_report_path(script, args):
    if not _is_fspt_acceptance(script):
        return None
    if args.count("--json-out") != 1 or args[-1] == "--json-out":
        raise RuntimeError(f"{script}: one explicit --json-out is required")
    report = Path(args[args.index("--json-out") + 1])
    if (not report.is_absolute() or _RUN_DIRECTORY is None
            or not report.resolve().is_relative_to(_RUN_DIRECTORY.resolve())):
        raise RuntimeError(f"{script}: report must be inside this qualification run")
    return report


def _require_new_fspt_report(report):
    if any(path.exists() or path.is_symlink()
           for path in (report, report.with_suffix(".receipt.json"))):
        raise RuntimeError(f"FSPT acceptance report or receipt already exists: {report}")


def _reject_json_constant(value):
    raise ValueError(f"non-JSON constant {value}")


def _record_fspt_report(label, script, path, *, invocation=None):
    from tools.gate.qualification import atomic_json
    from tools.gate.fspt_evidence import validate_report

    if not path.is_file() or path.is_symlink():
        raise RuntimeError(f"{label}: missing FSPT acceptance report: {path}")
    try:
        payload = path.read_bytes()
        report = json.loads(payload.decode("utf-8"), parse_constant=_reject_json_constant)
    except (ValueError, OSError) as exc:
        raise RuntimeError(f"{label}: invalid JSON in FSPT acceptance report {path}: {exc}") from exc
    if not isinstance(report, dict):
        raise RuntimeError(f"{label}: expected a JSON object in FSPT acceptance report: {path}")
    if report.get("status") != "VERIFIED":
        raise RuntimeError(f"{label}: FSPT acceptance report status {report.get('status')!r}: {path}")
    invocation = None if invocation is None else [str(arg) for arg in invocation]
    originals = validate_report(ROOT, script, path, report, _QUALIFICATION,
                                invocation=invocation)
    receipt = {"step": label, "script": script, "report": str(path), "status": "VERIFIED",
               "run_id": _RUN_DIRECTORY.name, "sha256": hashlib.sha256(payload).hexdigest(),
               "evidence_files": originals, "invocation": invocation}
    atomic_json(path.with_suffix(".receipt.json"), receipt)
    _FSPT_REPORTS[script] = receipt


def _fspt_report_manifest():
    from tools.gate.qualification import sha256

    for receipt in _FSPT_REPORTS.values():
        report = Path(receipt["report"])
        if not report.is_file() or report.is_symlink() or sha256(report) != receipt["sha256"]:
            raise RuntimeError(f"FSPT acceptance report changed or disappeared: {report}")
        for name, expected in receipt.get("evidence_files", {}).items():
            original = Path(name)
            if not original.is_file() or original.is_symlink() or sha256(original) != expected:
                raise RuntimeError(f"FSPT original evidence changed or disappeared: {original}")
    return dict(_FSPT_REPORTS)


def _run(label, command, env=None, reject_output=False, expect_marker=None):
    """Run a gate lane, optionally requiring positive proof in stdout.

    Blender can return process exit code 0 when a Python script did not finish
    or raised inside a UI callback. A zero exit and absence of known failure
    text is therefore insufficient: every Blender lane must emit its explicit
    success marker.
    """
    _emit(f"\n== {label} ==\n" + " ".join(str(x) for x in command) + "\n")
    start = time.perf_counter()
    try:
        report = None
        if "--python" in command:
            script_index = command.index("--python") + 1
            script = command[script_index]
            report = _fspt_report_path(script, command[script_index + 1:])
            if report is not None:
                _require_new_fspt_report(report)
        _run_step(label, command, env, reject_output, expect_marker)
        if report is not None:
            _record_fspt_report(label, script, report, invocation=command[script_index + 1:])
    finally:
        seconds = time.perf_counter() - start
        STEP_TIMES.append((label, round(seconds, 1)))
        _emit(f"[time] {label}: {seconds:.1f}s\n")


def _run_step(label, command, env, reject_output, expect_marker):
    capture = reject_output or expect_marker is not None or _buffered()
    if not capture:
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        return
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="backslashreplace",
    )
    output = result.stdout or ""
    if output:
        _emit(output if output.endswith("\n") else output + "\n")
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, command)
    if not reject_output and expect_marker is None:
        return
    for marker in BLENDER_FAILURE_MARKERS:
        if marker in output:
            raise subprocess.CalledProcessError(1, command)
    if expect_marker is not None and expect_marker not in output:
        _emit(f"Missing required success marker {expect_marker!r} from {label}\n")
        raise subprocess.CalledProcessError(1, command)


# Per-step wall time, printed as it happens and summarised when the gate ends.
STEP_TIMES = []
_GATE_START = time.perf_counter()
_LOCAL = threading.local()


def _buffered():
    return getattr(_LOCAL, "parts", None) is not None


def _emit(text):
    """Print, or keep the text for a parallel step to print in order later."""
    parts = getattr(_LOCAL, "parts", None)
    if parts is None:
        print(text, end="", flush=True)
    else:
        parts.append(text)


def _run_parallel(steps, max_workers=4):
    """Run independent ``(label, command, kwargs)`` steps, or lanes, concurrently.

    A step may instead be a callable lane that runs several steps in sequence.
    Each step's output is printed whole, in the listed order, once all have
    finished; the first failing step (in that order) is then re-raised.
    """
    def work(step):
        _LOCAL.parts = []
        try:
            if callable(step):
                step()
            else:
                label, command, kwargs = step
                _run(label, command, **kwargs)
            return _LOCAL.parts, None
        except BaseException as exc:  # noqa: BLE001 - re-raised below, in order
            return _LOCAL.parts, exc
        finally:
            _LOCAL.parts = None

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        outcomes = list(pool.map(work, steps))
    first_error = None
    for parts, error in outcomes:
        print("".join(parts), end="", flush=True)
        first_error = first_error or error
    seconds = time.perf_counter() - start
    STEP_TIMES.append((f"parallel group ({len(steps)} steps, wall)", round(seconds, 1)))
    print(f"[time] parallel group of {len(steps)} steps: {seconds:.1f}s wall", flush=True)
    if first_error is not None:
        raise first_error


# Scripts that hide CUDA from Warp (CUDA_VISIBLE_DEVICES=-1) to prove the
# add-on works without a GPU.  The variable only takes effect before CUDA is
# initialized in the process, and earlier batch scripts initialize it, so
# these always run alone in a fresh Blender.
CUDA_HIDDEN_ACCEPTANCE = frozenset({
    "tests/acceptance/blender_paused_cache_output_acceptance.py",
    "tests/acceptance/blender_alembic_export_acceptance.py",
    "tests/acceptance/blender_collider_body_type_acceptance.py",
    "tests/acceptance/blender_rigid_publication_acceptance.py",
    "tests/acceptance/blender_usd_export_acceptance.py",
})


def _background_report_args(script, args, attempt):
    if not _is_fspt_acceptance(script):
        return args
    if _RUN_DIRECTORY is None:
        raise RuntimeError(f"{script}: no qualification run for FSPT report")
    name = Path(script).stem.removeprefix("blender_fspt_")
    report = _RUN_DIRECTORY / "fspt" / f"{name}-{attempt}" / "report.json"
    if "--json-out" in args:
        report_index = args.index("--json-out") + 1
        return (*args[:report_index], str(report), *args[report_index + 1:])
    return (*args, "--json-out", str(report))


def _run_alone(blender_exe, env, label, script, args, marker):
    args = _background_report_args(script, args, "standalone")
    _run(label, _blender(blender_exe, "--background", "--factory-startup", "--python",
                         script, *(("--", *args) if args else ())),
         env=env, reject_output=True, expect_marker=marker)


def _run_acceptance_batch(blender_exe, env, entries, name="gate_batch"):
    """Run ``(label, script, args, marker)`` entries in one Blender session.

    A script that does not pass inside the batch, or that the batch never
    reached, is rerun alone exactly as before batching; that standalone run
    decides its verdict.  ``CUDA_HIDDEN_ACCEPTANCE`` scripts skip the batch and
    run alone.  ``name`` keeps concurrent batches' files apart.
    """
    alone = [entry for entry in entries if entry[1] in CUDA_HIDDEN_ACCEPTANCE]
    entries = [entry for entry in entries if entry[1] not in CUDA_HIDDEN_ACCEPTANCE]
    for entry in alone:
        _run_alone(blender_exe, env, *entry)
    if not entries:
        return
    out = ROOT / "artifacts" / name
    out.mkdir(parents=True, exist_ok=True)
    spec_path, results_path = out / "spec.json", out / "results.json"
    results_path.unlink(missing_ok=True)
    batch_entries = []
    for _label, script, args, marker in entries:
        args = _background_report_args(script, args, "batch")
        report = _fspt_report_path(script, args)
        if report is not None:
            _require_new_fspt_report(report)
        batch_entries.append({"script": script, "args": list(args), "marker": marker})
    spec_path.write_text(json.dumps({
        "failure_markers": list(BLENDER_FAILURE_MARKERS),
        "entries": batch_entries,
    }, indent=2), encoding="utf-8")
    try:
        _run(f"Blender acceptance batch ({len(entries)} scripts)", _blender(
            blender_exe, "--background", "--factory-startup", "--python",
            "tools/gate/run_blender_batch.py", "--", str(spec_path), str(results_path),
        ), env=env, expect_marker="BATCH-COMPLETE")
    except subprocess.CalledProcessError as exc:
        _emit(f"acceptance batch ended early ({exc}); unfinished scripts run alone\n")
    try:
        results = json.loads(results_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        results = []
    passed = {item["script"] for item in results if item.get("passed") is True}
    for item in results:
        STEP_TIMES.append((f"  batch: {item['script']}", item.get("seconds")))
    for (label, script, args, marker), batch_entry in zip(entries, batch_entries, strict=True):
        if script in passed:
            report = _fspt_report_path(script, batch_entry["args"])
            if report is None:
                continue
            try:
                _record_fspt_report(label, script, report, invocation=batch_entry["args"])
            except RuntimeError as exc:
                _emit(f"\n{exc}\n")
            else:
                continue
        _emit(f"\nbatch did not pass {script}; rerunning it alone\n")
        _run_alone(blender_exe, env, label, script, args, marker)


# Acceptance scripts kept off the concurrent lanes: they read device free
# memory or bound wall time, or read the demo files the demo lane rebuilds.
QUIET_ACCEPTANCE = frozenset({
    "tests/acceptance/blender_allocation_accounting_acceptance.py",
    "tests/acceptance/blender_allocation_accounting_controls.py",
    "tests/acceptance/blender_memory_safety_gate.py",
    "tests/acceptance/blender_capacity_planner_acceptance.py",
    "tests/acceptance/blender_phase4_live_interaction_acceptance.py",
    "tests/acceptance/blender_closed_domain_stability_acceptance.py",
    "tests/acceptance/blender_demo_gallery_acceptance.py",
})
# The longest acceptance script; its own batch runs beside the others.
SOLO_ACCEPTANCE = frozenset({"tests/acceptance/blender_cache_v3_stamp_acceptance.py"})


def _acceptance_entries():
    """Every background acceptance script as ``(label, script, args, marker)``."""
    entries = [(script, script, (), marker) for script, marker in BACKGROUND_ACCEPTANCE]
    for label, script, report, marker in REPORT_ACCEPTANCE:
        entries.append((label, script, ("--json-out", os.path.abspath(report)), marker))
    for capability, marker in SOURCE_REPORT_ACCEPTANCE:
        entries.append((
            f"{capability} acceptance", f"tests/acceptance/blender_{capability}_acceptance.py",
            ("--json-out", os.path.abspath(f"artifacts/phase2_source_acceptance/{capability}.json")),
            marker))
    return entries


def _print_quick_pass():
    print("\nQUICK-GATE-PASS")
    print("Quick tier: no demo rebuild/analysis, GUI lanes or performance budget; "
          "not release evidence and writes no manifest.")


def _print_timing():
    if not STEP_TIMES:
        return
    total = time.perf_counter() - _GATE_START
    print("\n== gate step timing ==")
    for label, seconds in STEP_TIMES:
        print(f"{seconds if seconds is not None else '?':>8}s  {label}")
    print(f"{round(total, 1):>8}s  total wall time")
    try:
        path = ROOT / "artifacts" / "gate_timing.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([{"step": label, "seconds": seconds}
                                    for label, seconds in STEP_TIMES], indent=2) + "\n",
                        encoding="utf-8")
    except OSError:
        pass


def _check_no_tracked_npz():
    out = subprocess.check_output(["git", "ls-files", "*.npz"], cwd=ROOT, text=True)
    files = [line for line in out.splitlines() if line.strip()]
    if files:
        print("Tracked .npz artifacts are not allowed:")
        for path in files[:50]:
            print(f"  {path}")
        if len(files) > 50:
            print(f"  ... {len(files) - 50} more")
        raise SystemExit(1)


def _check_no_tracked_ignored_files():
    out = subprocess.check_output(
        ["git", "ls-files", "-ci", "--exclude-standard"],
        cwd=ROOT,
        text=True,
    )
    files = [line for line in out.splitlines() if line.strip()]
    if files:
        print("Tracked files matching ignore rules are not allowed:")
        for path in files[:50]:
            print(f"  {path}")
        if len(files) > 50:
            print(f"  ... {len(files) - 50} more")
        raise SystemExit(1)


def _git_text(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    except Exception as exc:  # noqa: BLE001 - metadata should not hide gate checks
        return f"unavailable: {exc}"


def _print_gate_metadata(blender_exe, blender_py, include_gui, env):
    status = _git_text("status", "--porcelain")
    ignored = _git_text("ls-files", "-ci", "--exclude-standard")
    print("\n== gate metadata ==")
    print(f"timestamp_utc: {_dt.datetime.now(_dt.UTC).isoformat()}")
    print(f"git_head: {_git_text('rev-parse', '--short=12', 'HEAD')}")
    print(f"git_dirty: {bool(status)}")
    print(f"tracked_ignored_files: {bool(ignored)}")
    print(f"blender_exe: {blender_exe}")
    print(f"blender_py: {blender_py}")
    print("blender_user_extensions: "
          + (env.get("BLENDER_USER_EXTENSIONS") or "BLENDER_USER_RESOURCES/extensions"))
    print(f"gui_acceptance: {'included' if include_gui else 'not-run-headless-gate'}")


_QUALIFICATION = None
_FROZEN_SOURCE = None
_RUN_DIRECTORY = None
_RUN_ID = None
_FINAL_SOURCE_FILES = None
_FSPT_REPORTS = {}


def _begin_invocation():
    """Archive the previous receipt before any fallible admission step."""
    from tools.gate import qualification as q
    global _RUN_ID, _RUN_DIRECTORY, _QUALIFICATION, _FROZEN_SOURCE, _FINAL_SOURCE_FILES
    _RUN_ID = uuid.uuid4().hex
    _RUN_DIRECTORY = ROOT / "artifacts/qualification_runs" / _RUN_ID
    _RUN_DIRECTORY.mkdir(parents=True, exist_ok=False)
    _QUALIFICATION = _FROZEN_SOURCE = _FINAL_SOURCE_FILES = None
    _FSPT_REPORTS.clear()
    if GATE_MANIFEST.exists():
        os.replace(GATE_MANIFEST, _RUN_DIRECTORY / "prior_manifest.json")
    q.atomic_json(_RUN_DIRECTORY / "invocation.json", {"run_id": _RUN_ID, "status": "admitting"})


def _demo_semantics(blender_exe, env):
    from tools.gate import qualification as q
    result = {}
    for relative in sorted(q.GENERATED_DEMOS):
        report = _RUN_DIRECTORY / (Path(relative).stem + "-semantics.json")
        report.unlink(missing_ok=True)
        subprocess.run(_blender(blender_exe, "--background", "--factory-startup",
            "--python-exit-code", "1", "--python", str(ROOT / "tools/gate/observe_environment.py"),
            "--", "--scene", str(ROOT), str(ROOT / relative), str(report)),
            cwd=ROOT, env=env, check=True)
        result[relative] = json.loads(report.read_text())["semantic_fingerprint"]
    return result


def _admit_qualification(blender_exe, blender_py, env, quick=False):
    from tools.gate import qualification as q
    global _QUALIFICATION, _FROZEN_SOURCE
    _FROZEN_SOURCE = q.freeze_source(ROOT)
    runtime = q.observe_runtime(ROOT, blender_exe, blender_py, env, _RUN_DIRECTORY,
                                _FROZEN_SOURCE["verifier_fingerprint"])
    _QUALIFICATION = dict(runtime, run_id=_RUN_ID, gitStatus=[],
        source_fingerprint=_FROZEN_SOURCE["source_fingerprint"],
        verifier_fingerprint=_FROZEN_SOURCE["verifier_fingerprint"],
        environment_request=str(_RUN_DIRECTORY / "environment-request.json"),
        generated_semantics={} if quick else _demo_semantics(blender_exe, env))
    context = _RUN_DIRECTORY / "context.json"
    q.atomic_json(context, dict(_QUALIFICATION, frozen_source=_FROZEN_SOURCE))
    env["FLUIDSIM_QUALIFICATION_CONTEXT"] = str(context)


def _finish_qualification(blender_exe, blender_py, env):
    global _FINAL_SOURCE_FILES
    from tools.gate import qualification as q
    if _QUALIFICATION is None or _FROZEN_SOURCE is None:
        raise RuntimeError("missing qualification admission")
    semantics = _demo_semantics(blender_exe, env) if _QUALIFICATION["generated_semantics"] else {}
    changes = q.check_source(ROOT, _FROZEN_SOURCE, _QUALIFICATION["generated_semantics"], semantics)
    final_files = q.source_files(ROOT)
    observed = q.observe_runtime(ROOT, blender_exe, blender_py, env, _RUN_DIRECTORY / "final",
                                 _FROZEN_SOURCE["verifier_fingerprint"])
    if observed["environment_fingerprint"] != _QUALIFICATION["environment_fingerprint"]:
        raise RuntimeError("observed environment changed during qualification")
    q.check_source(ROOT, _FROZEN_SOURCE, _QUALIFICATION["generated_semantics"], semantics)
    if q.source_files(ROOT) != final_files:
        raise RuntimeError("source changed during final environment observation")
    _FINAL_SOURCE_FILES = final_files
    _QUALIFICATION["generated_demo_exceptions"] = changes
    _QUALIFICATION["final_source_fingerprint"] = q.fingerprint(final_files)


def _assert_receipt_inputs():
    from tools.gate import qualification as q
    if _FROZEN_SOURCE is not None:
        q.check_source(ROOT, _FROZEN_SOURCE, _QUALIFICATION["generated_semantics"],
                       _QUALIFICATION["generated_semantics"])
    if (_FINAL_SOURCE_FILES is None or _FROZEN_SOURCE is None
            or q.source_files(ROOT) != _FINAL_SOURCE_FILES
            or _git_text("rev-parse", "HEAD") != _FROZEN_SOURCE["git_head"]):
        raise RuntimeError("source changed or final qualification is missing; no receipt issued")


def _expected_budget_binding(demo=None):
    from tools.gate import qualification as q
    if _QUALIFICATION is None:
        raise RuntimeError("missing current observed environment qualification provenance")
    return dict(_QUALIFICATION, source_fingerprint=(
        q.measurement_sources(ROOT, demo, _QUALIFICATION.get("generated_semantics"))
        if demo else _QUALIFICATION["source_fingerprint"]))


def _clear_gate_manifest():
    try:
        GATE_MANIFEST.unlink()
    except FileNotFoundError:
        pass


def _version_constant(name):
    namespace = {}
    source = ROOT / "fluidSim_warp_blender51" / "version.py"
    exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), namespace)
    return namespace[name]


def _fluidsim_version():
    return _version_constant("VERSION_STRING")


# Sources and saved workloads the budget trials execute, per demo. The add-on
# and the benchmark harness time every demo. The gate rebuilds dam_break and
# crown_splash, so their input is the builder; paddle_stir and chromatic_vortex
# are read from disk unchanged. Documentation cannot change a timing. The
# evaluator (tools/performance_budget.py) only judges the saved raw runs, so a
# change to it re-judges them instead of re-measuring, and this orchestrator is
# not run by a trial.
_SHARED_BUDGET_SOURCES = (
    "fluidSim_warp_blender51", "tools/repo_addon_loader.py", "tools/benchmark_demo_trial.py",
    "tools/benchmark_versions.py",
)
_DEMO_BUDGET_SOURCES = {
    "crown_splash": ("tools/demos",),
    "dam_break": ("tools/demos",),
    "paddle_stir": ("demos/paddle_stir.blend",),
    "chromatic_vortex": ("demos/chromatic_vortex.blend",),
}
_BUDGET_EXCLUDES = (":(exclude)*.md", ":(exclude)fluidSim_warp_blender51/docs")


def _budget_sources(demo=None):
    """Pathspecs that can change ``demo``'s timing (every demo's when None)."""
    if demo is None:
        own = tuple(dict.fromkeys(
            source for sources in _DEMO_BUDGET_SOURCES.values() for source in sources))
    else:
        own = _DEMO_BUDGET_SOURCES[demo]
    return _SHARED_BUDGET_SOURCES + own + _BUDGET_EXCLUDES


_BUDGET_SOURCES = _budget_sources()
PERFORMANCE_SUMMARY = Path("artifacts") / "performance_budget" / "summary.json"
CARRIED_SUMMARY = Path("artifacts") / "performance_budget" / "carried_summary.json"


def _budget_sources_changed_since(measured_head, demo=None):
    """Budget sources that differ from the measured commit, committed or not."""
    if not measured_head:
        return "no measured commit recorded"
    sources = _budget_sources(demo)
    committed = _git_text("diff", "--name-only", measured_head, "HEAD", "--", *sources)
    uncommitted = _git_text("status", "--porcelain", "--", *sources)
    return "\n".join(part for part in (committed, uncommitted) if part)


def _demo_provenance(report, demo):
    """(measured commit, candidate inventory) of one demo's saved runs.

    Summaries written before per-demo reuse measured every demo together.
    """
    heads = report.get("demoMeasuredAt") or {}
    inventories = report.get("demoInventory") or {}
    return (heads.get(demo, report.get("gitHead")),
            inventories.get(demo, report.get("candidateInventorySha256")))


def _reusable_budget_demos():
    """Demos whose saved runs still cover HEAD; every other demo is measured.

    A demo's timing depends on the add-on, the benchmark harness and its own
    saved workload, not on documentation, rebuilt demo bytes or the evaluator.
    Its runs are reused while none of its sources changed since they were
    measured and the current evaluator still passes them.
    """
    from tools.performance_budget import DEMOS, evaluate_budget
    try:
        report = json.loads((ROOT / PERFORMANCE_SUMMARY).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return frozenset()
    if (not isinstance(report, dict) or not isinstance(report.get("runs"), list)
            or report.get("passed") is not True):
        return frozenset()
    from tools.gate import qualification as q
    try:
        # The summary may combine demos measured on different source commits.
        # Each raw demo below must independently match its current exact inputs.
        expected = dict(_expected_budget_binding(), source_fingerprint=report.get('source_fingerprint'))
        q.validate_binding(report, expected)
    except RuntimeError:
        return frozenset()
    verdict = evaluate_budget(report["runs"])
    if verdict["status"] == "invalid":
        # Invalid evidence names its demo or its run; anything else rules out every demo.
        blamed = [_blamed_demo(reason, report["runs"], DEMOS) for reason in verdict["reasons"]]
        if None in blamed:
            return frozenset()
        failing = set(blamed)
    else:
        failing = {demo for demo, result in verdict["demos"].items() if not result["passed"]}
    reusable = set()
    for demo in DEMOS:
        measured_head = _demo_provenance(report, demo)[0]
        if demo not in failing and not _budget_sources_changed_since(measured_head, demo):
            try:
                for run in report['runs']:
                    if run['workload'] == demo:
                        q.validate_binding(run, _expected_budget_binding(demo))
                        q.retained_trial(run)
            except RuntimeError:
                continue
            reusable.add(demo)
    return frozenset(reusable)


def _blamed_demo(reason, runs, demos):
    """The demo an invalid-evidence reason is about, or None if it is unclear."""
    named = [demo for demo in demos if demo in reason]
    if len(named) == 1:
        return named[0]
    match = re.match(r"run\[(\d+)\]", reason)
    if match and int(match.group(1)) < len(runs) and isinstance(runs[int(match.group(1))], dict):
        workload = runs[int(match.group(1))].get("workload")
        return workload if workload in demos else None
    return None


def _rejudge_budget():
    """Verify an unchanged qualified measurement without rewriting its receipt."""
    return _validate_performance_evidence(reuse=True)


def _carry_prior_budget():
    """Copy the summary aside: the runner replaces it before it measures."""
    carried = ROOT / CARRIED_SUMMARY
    carried.write_bytes((ROOT / PERFORMANCE_SUMMARY).read_bytes())
    return str(carried)


def _validate_performance_evidence(reuse=False):
    """Check the stored budget; ``reuse`` admits demos measured on earlier commits."""
    from tools.benchmark_versions import REFERENCE_COMMITS, _inventory
    from tools.performance_budget import DEMOS, evaluate_budget
    performance = ROOT / PERFORMANCE_SUMMARY
    report = json.loads(performance.read_text(encoding="utf-8"))
    from tools.gate import qualification as q
    expected = _expected_budget_binding()
    if reuse:
        expected = dict(expected, source_fingerprint=report.get('source_fingerprint'))
    q.validate_binding(report, expected)
    if report.get("passed") is not True:
        raise RuntimeError("missing passing performance budget evidence for this HEAD")
    head = _git_text("rev-parse", "HEAD")
    provenance = {demo: _demo_provenance(report, demo) for demo in DEMOS}
    inventory = None
    for demo, (measured_head, measured_inventory) in provenance.items():
        if measured_head == head:
            if inventory is None:
                inventory = _inventory(ROOT)
            if measured_inventory == inventory:
                continue
            if not reuse:
                raise RuntimeError("source or demo bytes changed after the performance comparison")
        elif not reuse:
            raise RuntimeError("missing passing performance budget evidence for this HEAD")
        # A rebuilt demo blend differs in compressed bytes only, so a reused
        # comparison binds the measured commit and the demo's unchanged sources.
        changed = _budget_sources_changed_since(measured_head, demo)
        if changed:
            raise RuntimeError(
                f"{demo}: sources changed since the reused performance comparison:\n{changed}")
    recomputed = evaluate_budget(report.get("runs"))
    if not recomputed["passed"]:
        raise RuntimeError("raw performance evidence does not satisfy the budget")
    if any(report.get(key) != value for key, value in recomputed.items()):
        raise RuntimeError("stored performance summary differs from raw evidence")
    if report.get("referenceCommits") != REFERENCE_COMMITS:
        raise RuntimeError("performance reference commits differ from pinned releases")
    observed_sources = {}
    measurement_ids = {}
    for run in report['runs']:
        q.validate_binding(run, _expected_budget_binding(run['workload']))
        q.retained_trial(run)
        demo = run['workload']
        if demo in measurement_ids and measurement_ids[demo] != run['run_id']:
            raise RuntimeError('raw trials mix different measurement run IDs')
        measurement_ids[demo] = run['run_id']
        baseline = run['label'] == 'baseline'
        measured_head, measured_inventory = provenance[run['workload']]
        expected_head = REFERENCE_COMMITS[run['referenceVersion']] if baseline else measured_head
        root_inventory = run.get('rootInventorySha256')
        root = Path(run['root'])
        if (run.get('gitHead') != expected_head
                or run.get('candidateInventorySha256') != measured_inventory
                or type(run.get('processId')) is not int or run['processId'] <= 0
                or not isinstance(root_inventory, str) or len(root_inventory) != 64
                or any(value not in '0123456789abcdef' for value in root_inventory)
                or Path(run.get('addon', '')).resolve() != (root / 'fluidSim_warp_blender51/__init__.py').resolve()
                or (not baseline and root_inventory != measured_inventory)):
            raise RuntimeError('raw performance trial provenance is not bound to selected sources')
        # Each demo's runs come from one measurement; demos may come from different ones.
        cohort = (run['referenceVersion'] if baseline else 'candidate', run['workload'])
        observed = (str(root.resolve()), root_inventory)
        if cohort in observed_sources and observed_sources[cohort] != observed:
            raise RuntimeError('raw performance source inventory changes between trials')
        observed_sources[cohort] = observed
    return report


def _write_gate_manifest(blender_exe, warp_version=None, reuse_budget=False):
    from tools.performance_budget import DEMOS as report_demos
    report = _validate_performance_evidence(reuse=True) if reuse_budget else _validate_performance_evidence()
    artifact = ROOT / "artifacts" / "demo_analysis" / "analysis_report.json"
    if not artifact.is_file():
        raise RuntimeError(f"missing generated demo artifact: {artifact}")
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    performance = Path(report["retained_summary"])
    if json.loads(performance.read_text(encoding="utf-8")) != report:
        raise RuntimeError("retained measurement summary differs from selected evidence")
    manifest = {
        **_QUALIFICATION,
        "gate_run_at": _dt.datetime.now(_dt.UTC).isoformat(),
        "gate_verdict": "FULL-PRODUCTION-GATE-PASS",
        "git_head": _git_text("rev-parse", "HEAD"),
        "fluidsim_version": _fluidsim_version(),
        "warp_version": warp_version,
        "blender_executable": str(blender_exe),
        "include_gui": True,
        "demo_artifact": "artifacts/demo_analysis/analysis_report.json",
        "demo_artifact_sha256": digest,
        "performance_artifact": str(performance),
        "performance_artifact_sha256": hashlib.sha256(performance.read_bytes()).hexdigest(),
        "performance_reference_commits": report["referenceCommits"],
        "performance_budget_reused": bool(reuse_budget),
        "performance_budget_measured_at": {
            demo: _demo_provenance(report, demo)[0] for demo in report_demos},
        "fspt_acceptance_reports": _fspt_report_manifest(),
    }
    from tools.gate import qualification as q
    _assert_receipt_inputs()
    q.atomic_json(_RUN_DIRECTORY / "manifest.json", manifest)
    q.atomic_json(GATE_MANIFEST, manifest)


def main(argv=None):
    """Run storage regressions/reports around the unchanged production gate."""
    from tools.storage_hygiene.integration import production_storage

    global _GATE_START
    _GATE_START = time.perf_counter()
    STEP_TIMES.clear()
    _begin_invocation()
    with production_storage(ROOT):
        try:
            return _production_main(argv)
        finally:
            _print_timing()


def _production_main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run FluidSim verification gates with explicit GUI semantics.",
        epilog=(
            "Default status is HEADLESS-GATE-PASS. Use --include-gui for "
            "FULL-PRODUCTION-GATE-PASS. Metadata printed at start includes "
            "timestamp, git head, dirty state, tracked ignored-file state, "
            "resolved Blender paths, and GUI inclusion."
        ),
    )
    parser.add_argument(
        "--include-gui",
        action="store_true",
        help="also run tests/acceptance/blender_gui_acceptance.py and report full production proof",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="fast tier for localized changes: hygiene, Python/CUDA checks, release validators "
             "and the acceptance batch; no demo rebuild, GUI or budget, and no manifest",
    )
    budget = parser.add_mutually_exclusive_group()
    budget.add_argument(
        "--reuse-budget",
        action="store_true",
        help="fail instead of measuring when no passing budget covers the current budget sources "
             "(by default the gate reuses one when it can and measures otherwise)",
    )
    budget.add_argument(
        "--measure-budget",
        action="store_true",
        help="re-measure the performance budget even when a passing one still covers the sources",
    )
    args = parser.parse_args(argv)
    if args.quick and (args.include_gui or args.reuse_budget or args.measure_budget):
        parser.error("--quick cannot be combined with --include-gui or a budget option")
    blender_exe = os.environ.get("BLENDER_EXE", DEFAULT_BLENDER_EXE)
    blender_py = os.environ.get("BLENDER_PY", DEFAULT_BLENDER_PY)
    include_gui = not args.quick and (
        args.include_gui or os.environ.get("FLUIDSIM_FULL_GUI_ACCEPTANCE") == "1")
    env = _env()

    _print_gate_metadata(blender_exe, blender_py, include_gui, env)
    _admit_qualification(blender_exe, blender_py, env, args.quick)
    _run("git whitespace", ["git", "diff", "--check"])
    _check_no_tracked_npz()
    _check_no_tracked_ignored_files()
    warp_root = _check_certified_warp(blender_py, env)
    python_checks = [("python syntax", [
        blender_py, "-m", "py_compile",
        "tools/profiling/profile_gpu_solver.py",
        "tools/profiling/profile_user_path.py",
        "tools/demos/analyze_demos.py",
        "tools/demos/build_demo_scenes.py",
        "tools/demos/check_demo_blends.py",
        "tools/run_production_gate.py",
        "tools/benchmark_versions.py",
        "tools/benchmark_demo_trial.py",
        "tools/performance_budget.py",
        "tools/gate/validate_gui_playback_report.py",
        "tests/acceptance/blender_cache_export_pipeline.py",
        "tests/acceptance/blender_memory_safety_gate.py",
        "tests/acceptance/blender_allocation_accounting_acceptance.py",
        "tests/acceptance/blender_allocation_accounting_controls.py",
        "tests/acceptance/blender_mesh_source_acceptance.py",
        "tests/acceptance/blender_force_region_acceptance.py",
        "tests/acceptance/blender_phase3_source_ui_acceptance.py",
        "tests/acceptance/blender_capacity_planner_acceptance.py",
        "tests/acceptance/blender_simulation_admission_acceptance.py",
        "tests/acceptance/blender_closed_domain_stability_acceptance.py",
        "tests/acceptance/blender_custom_effects_acceptance.py",
        "tests/acceptance/blender_phase3_profile_safe_review.py",
        "tests/acceptance/blender_phase4_live_interaction_acceptance.py",
        "tests/acceptance/blender_gui_acceptance.py",
        "tests/acceptance/blender_fspt_viewport_acceptance.py",
        "tests/acceptance/blender_fspt_live_acceptance.py",
        "tests/acceptance/blender_fspt_async_viewport_acceptance.py",
        "tests/acceptance/blender_fspt_async_live_acceptance.py",
        "tests/acceptance/blender_fspt_device_viewport_acceptance.py",
        "tests/acceptance/blender_gui_playback_probe.py",
        "tests/acceptance/blender_rigid_authoring_ui_acceptance.py",
        "tests/acceptance/blender_viewport_2frame_gate.py",
        "tests/acceptance/blender_pre_bridge_file_acceptance.py",
        "tests/acceptance/_phase2_source_acceptance_common.py",
        "tests/acceptance/_offscreen_view3d.py",
        *(script for script, _ in BACKGROUND_ACCEPTANCE),
        *(script for _label, script, _report, _marker in REPORT_ACCEPTANCE),
        *(f"tests/acceptance/blender_{capability}_acceptance.py"
          for capability, _ in SOURCE_REPORT_ACCEPTANCE),
        *(f"tools/release/validate_{check}_blender.py"
          for check, _, _ in RELEASE_BLENDER_VALIDATORS),
        "tools/gate/run_blender_batch.py",
    ], {"env": env})]
    python_checks.append(("pytest CUDA regressions", [
        blender_py, "-m", "pytest",
        "tests/solver/test_pressure_projection_regressions.py",
        "tests/cache_io/test_cache_io.py",
        "tests/cache_io/test_io_path_policy.py",
        "-q",
    ], {"env": env}))
    for script in (
        "tests/scripts/smoke_core.py",
        "tests/scripts/smoke_solver.py",
        "tests/validation/test_solver_validation.py",
        "tests/validation/test_validation.py",
    ):
        python_checks.append((script, [blender_py, script], {"env": env}))
    python_checks.append(("GPU profiler smoke", [
        blender_py, "tools/profiling/profile_gpu_solver.py",
        "--device", "cuda:0",
        "--frames", "3",
        "--warmup", "1",
        "--emit-frames", "2",
        "--voxel-size", "0.1",
        "--max-particles", "100000",
        "--max-whitewater", "50000",
        "--no-surface",
    ], {"env": env}))
    # Hosted CI runs these on Warp CPU; the release gate is where they run on CUDA.
    for check in RELEASE_WARP_VALIDATORS:
        python_checks.append((f"{check} kernels on CUDA", [
            blender_py, f"tools/release/validate_{check}_warp.py",
            "--expected-warp-root", warp_root,
            "--device", "cuda:0",
            "--report-json",
            os.path.abspath(f"artifacts/release_validation/{check}-warp-cuda-validation.json"),
        ], {"env": env}))
    # Independent processes; each one's output is printed whole, in this order.
    _run_parallel(python_checks)
    def release_validators():
        for check, inputs, success_marker in RELEASE_BLENDER_VALIDATORS:
            _run(
                f"{check} release validation in Blender",
                _release_blender_validator_command(blender_exe, check, inputs, warp_root),
                env=_release_env(env),
                reject_output=True,
                expect_marker=success_marker,
            )

    entries = _acceptance_entries()
    if args.quick:
        release_validators()
        _run_acceptance_batch(blender_exe, env, entries)
        _finish_qualification(blender_exe, blender_py, env)
        _fspt_report_manifest()
        _print_quick_pass()
        return 0

    def demo_lane():
        for scene_name in CANONICAL_DEMO_SCENES:
            _run(f"demo cache build {scene_name}", _blender(
                blender_exe,
                "--background",
                "--factory-startup",
                "--python",
                "tools/demos/build_demo_scenes.py",
                "--",
                scene_name,
            ), env=env, reject_output=True, expect_marker="DEMO-BUILD-PASS")
        _run(
            "demo analysis", [blender_py, "tools/demos/analyze_demos.py"], env=env,
            expect_marker="DEMO-ANALYSIS-PASS (21/21)")
        _run("demo blend checks", _blender(
            blender_exe,
            "--background",
            "--factory-startup",
            "--python",
            "tools/demos/check_demo_blends.py",
        ), env=env, reject_output=True, expect_marker="DEMO-BLEND-CHECK-PASS")

    def acceptance_lane():
        release_validators()
        _run_acceptance_batch(blender_exe, env, [
            entry for entry in entries
            if entry[1] not in QUIET_ACCEPTANCE | SOLO_ACCEPTANCE])

    def solo_lane():
        _run_acceptance_batch(blender_exe, env, [
            entry for entry in entries if entry[1] in SOLO_ACCEPTANCE],
            name="gate_batch_solo")

    # Independent lanes: none reads a file another writes.  The quiet scripts
    # then run alone, after the demo rebuild some of them read.
    _run_parallel([acceptance_lane, solo_lane, demo_lane])
    _run_acceptance_batch(blender_exe, env, [
        entry for entry in entries if entry[1] in QUIET_ACCEPTANCE],
        name="gate_batch_quiet")
    if include_gui:
        _run("FSPT device publication and GUI-worker Final handoff", _blender(
            blender_exe, "--factory-startup", "--python-exit-code", "1",
            "--python", "tests/acceptance/blender_fspt_device_viewport_acceptance.py",
            "--", "--json-out", str(_RUN_DIRECTORY / "fspt-device-viewport.json"),
            "--deadline", "240",
        ), env=env, reject_output=True, expect_marker="FSPT-DEVICE-VIEWPORT-PASS")
        _run("FSPT asynchronous viewport lifecycle acceptance", _blender(
            blender_exe, "--factory-startup", "--python-exit-code", "1",
            "--python", "tests/acceptance/blender_fspt_async_viewport_acceptance.py",
            "--", "--json-out", str(_RUN_DIRECTORY / "fspt-async-viewport.json"),
            "--lifecycle-cycles", "50", "--deadline", "360",
        ), env=env, reject_output=True, expect_marker="FSPT-ASYNC-VIEWPORT-PASS")
        _run("FSPT changing asynchronous live surface acceptance", _blender(
            blender_exe, "--factory-startup", "--python-exit-code", "1",
            "--python", "tests/acceptance/blender_fspt_async_live_acceptance.py",
            "--", "--json-out", str(_RUN_DIRECTORY / "fspt-async-live.json"),
            "--blend", str(ROOT / "demos/dam_break.blend"), "--states", "240",
            "--soak-seconds", "600", "--deadline", "1800",
        ), env=env, reject_output=True, expect_marker="FSPT-ASYNC-LIVE-ACCEPTANCE-PASS")
        _run("FSPT rendered viewport acceptance", _blender(
            blender_exe,
            "--factory-startup",
            "--python",
            "tests/acceptance/blender_fspt_viewport_acceptance.py",
            "--", "--json-out", str(_RUN_DIRECTORY / "fspt-viewport.json"),
        ), env=env, reject_output=True, expect_marker="FSPT-VIEWPORT-PASS")
        _run("interactive GUI acceptance", _blender(
            blender_exe,
            "--factory-startup",
            "--python",
            "tests/acceptance/blender_gui_acceptance.py",
        ), env=env, reject_output=True, expect_marker="GUI-ACCEPTANCE-PASS")
        playback_report = os.path.abspath("artifacts/gui_playback_probe.json")
        # A stale passing artifact must never validate a probe that exited 0
        # without writing a new report.
        try:
            os.remove(playback_report)
        except FileNotFoundError:
            pass
        playback_env = env.copy()
        playback_env.update({
            "FLUIDSIM_PLAYBACK_BLEND": os.path.abspath("demos/dam_break.blend"),
            "FLUIDSIM_PLAYBACK_REPORT": playback_report,
        })
        _run("saved-demo GUI timeline playback", _blender(
            blender_exe,
            "--factory-startup",
            "--python",
            "tests/acceptance/blender_gui_playback_probe.py",
        ), env=playback_env, reject_output=True,
           expect_marker="GUI-PLAYBACK-PROBE-PASS")
        _run("saved-demo GUI playback report", [
            blender_py,
            "tools/gate/validate_gui_playback_report.py",
            playback_report,
            "--expected-blend",
            playback_env["FLUIDSIM_PLAYBACK_BLEND"],
        ], env=env, expect_marker="SAVED-DEMO-GUI-PLAYBACK-PASS")
        # Real mouse/keyboard events through Blender's event simulator.
        _run("rigid body authoring UI workflow", _blender(
            blender_exe,
            "--factory-startup",
            "--enable-event-simulate",
            "--python",
            "tests/acceptance/blender_rigid_authoring_ui_acceptance.py",
        ), env=env, reject_output=True,
           expect_marker="RIGID-AUTHORING-UI-ACCEPTANCE-PASS")
    if os.environ.get("FLUIDSIM_USER_PATH_PROFILE") == "1":
        _run("interactive user-path profile", _blender(
            blender_exe,
            "--background",
            "--factory-startup",
            "--python",
            "tools/profiling/profile_user_path.py",
            "--",
            "--frames",
            "6",
            "--voxel-size",
            "0.08",
            "--max-particles",
            "200000",
            "--collider-subdiv",
            "2",
            "--max-mean-view-ms",
            "120",
            "--max-mean-total-ms",
            "350",
            "--json-out",
            "artifacts/user_path_profile.json",
        ), env=env)
    # Run after demo rebuilds and GUI probes, so the budget covers the final
    # delivered saved files, not the pre-build inputs.
    from tools.performance_budget import DEMOS
    reusable = frozenset() if args.measure_budget else _reusable_budget_demos()
    if args.reuse_budget and reusable != frozenset(DEMOS):
        raise RuntimeError("--reuse-budget: no passing performance budget covers the current "
                           "budget sources; run without it to measure")
    measure = [demo for demo in DEMOS if demo not in reusable]
    reuse_budget = bool(reusable)
    if not measure:
        # Only the evaluator, documentation or rebuilt bytes changed: judge the
        # saved raw runs again rather than timing them again.
        _rejudge_budget()
        _validate_performance_evidence(reuse=True)
        print("\n== paired demo performance budget ==")
        print(f"reused {', '.join(DEMOS)}: no budget input changed since they were measured")
    else:
        command = [
            blender_py, "tools/benchmark_versions.py", "--demo-budget",
            "--blender", blender_exe, "--candidate-root", str(ROOT),
            "--trials", "8", "--frames", "48",
            "--out-dir", "artifacts/performance_budget",
        ]
        if reusable:
            print(f"\nperformance budget: reusing {', '.join(d for d in DEMOS if d in reusable)}; "
                  f"measuring {', '.join(measure)}")
            command += ["--demos", *measure, "--carry-summary", _carry_prior_budget()]
        _run("paired demo performance budget", command, env=env,
             expect_marker="PERFORMANCE-BUDGET-PASS")
        if reuse_budget:
            _validate_performance_evidence(reuse=True)
        else:
            _validate_performance_evidence()
    _finish_qualification(blender_exe, blender_py, env)
    if include_gui:
        _write_gate_manifest(
            blender_exe, _version_constant("CERTIFIED_WARP_VERSION"), reuse_budget)
        print("\nFULL-PRODUCTION-GATE-PASS")
    else:
        _fspt_report_manifest()
        print("\nHEADLESS-GATE-PASS")
        print("GUI acceptance not run; use --include-gui for full production proof.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as exc:
        print(f"\nPRODUCTION-GATE-FAIL: {exc}")
        sys.exit(exc.returncode or 1)
