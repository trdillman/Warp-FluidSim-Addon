"""Drive a shipped demo .blend in background Blender and measure it.

blender --background --factory-startup --python harness.py -- JSON_CONFIG

Config keys: repo, demo, out, mode (check | stages | kernels | hostprofile | pressure | hook),
reps, frames, wide (bool or null), cache, hook (path to a python file defining
``run(ctx)``, for mode "hook").
The add-on is loaded from source; Warp comes from the reusable runtime
(FLUIDSIM_WARP_RUNTIME picks 1.19 or 1.20).
"""
import collections
import hashlib
import json
import os
import statistics
import sys
import time
import traceback
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validation import (require, validate_instrumented_solver, validate_particle_snapshot,
                        validate_playback, validate_result)

CFG = json.loads(sys.argv[sys.argv.index("--") + 1])
REPO = Path(CFG["repo"])
sys.path.insert(0, str(REPO))
from tools.repo_addon_loader import enable_repo_addon  # noqa: E402

bpy.ops.wm.open_mainfile(filepath=str(REPO / "demos" / f"{CFG['demo']}.blend"))
enable_repo_addon(str(REPO))
import warp as wp  # noqa: E402

require(wp.__version__ == CFG["warp_full_version"], "unexpected Warp version")
require(Path(CFG["warp_site"]).resolve() in Path(wp.__file__).resolve().parents,
        "Warp was imported outside the selected runtime")
wp.config.kernel_cache_dir = CFG["cache"]
if CFG.get("wide") is not None:
    require(hasattr(wp.config, "enable_wide_array_access"), "wide array setting unavailable")
    wp.config.enable_wide_array_access = bool(CFG["wide"])
    require(wp.config.enable_wide_array_access == CFG["wide"], "wide setting mismatch")
wp.init()
DEVICE = "cuda:0"
require(wp.get_device(DEVICE).is_cuda, "CUDA device unavailable")
PKG = "fluidSim_warp_blender51"
bridge = sys.modules[PKG + ".blender.scene_bridge"]
scene = bpy.context.scene
fs = scene.fluidsim
fs.cache_enabled = False
fs.cache_playback_enabled = False
FRAMES = int(CFG.get("frames", scene.frame_end))
require(scene.frame_start < FRAMES <= scene.frame_end, "invalid measured frame range")

result = {"run_id": CFG["run_id"], "mode": CFG["mode"], "device": DEVICE,
          "lease_id": os.environ.get("BGATE_LEASE_ID"), "demo": CFG["demo"], "warp": wp.__version__, "warp_file": wp.__file__,
          "wide": getattr(wp.config, "enable_wide_array_access", None),
          "pid": os.getpid(), "frames": FRAMES, "runs": []}


def session():
    return bridge.session()


def start():
    """(Re)initialise the live solver at the first frame."""
    fs.live = False
    scene.frame_set(scene.frame_start)
    bridge.reset_simulation(scene)
    fs.live = True
    if session().solver is None:
        raise RuntimeError("live solver did not initialise: " + str(fs.status))
    require(wp.get_device(session().solver.device) == wp.get_device(DEVICE),
            "live solver is not on the benchmark CUDA device")


def digest(*, initial=False):
    positions = session().solver.particle_positions()
    validate_particle_snapshot(positions.size, np.isfinite(positions).all(), initial=initial)
    return hashlib.sha256(positions.tobytes()).hexdigest()


def play(on_frame=None, *, instrumented_solver=None):
    frame_ms = []
    solver = session().solver
    initial_frame = int(solver.frame)
    # Initial-fill sources seed during the first measured solver transition.
    initial_hash = digest(initial=True)
    states = []
    for frame in range(scene.frame_start + 1, FRAMES + 1):
        if on_frame:
            on_frame(frame)
        wp.synchronize_device(DEVICE)
        begin = time.perf_counter()
        scene.frame_set(frame)
        solver = session().solver
        require(solver is not None and fs.live, "solver stopped during playback")
        validate_instrumented_solver(instrumented_solver, solver)
        require(wp.get_device(solver.device) == wp.get_device(DEVICE), "solver device changed")
        solver.surface_mesh()
        wp.synchronize_device(DEVICE)
        frame_ms.append((time.perf_counter() - begin) * 1000)
        states.append(int(solver.frame))
    solver = session().solver
    verts, tris = solver.surface_mesh()
    final_hash = digest()
    validate_playback(initial_frame, FRAMES - scene.frame_start, frame_ms, states,
                      [initial_hash, final_hash])
    require(np.isfinite(verts).all() and verts.size > 0 and tris.size > 0,
            "invalid/empty surface output")
    require(int(fs.stat_particles) > 0, "no active particles")
    final = {"initial_hash": initial_hash, "frame_ms": frame_ms, "solver_frames": states,
             "particles": int(fs.stat_particles), "whitewater": int(fs.stat_whitewater),
             "tris": int(tris.size // 3), "hash": final_hash,
             "solver_frame": int(solver.frame), "status": fs.status}
    return frame_ms, final


class Stages:
    """Synchronised wall-clock timing of chosen methods (inclusive)."""

    SOLVER = ("_compute_substeps", "_rebuild_topology", "_clear_grid_fields",
              "_apply_collisions", "_update_moving_colliders", "_run_sourcing_phase", "_p2g",
              "_save_velocities", "_forces", "_viscosity", "_collision_faces", "_pressure",
              "_collider_material_response", "_sanitize", "_g2p_advect", "_sanitize_particles",
              "_lifecycle", "_relax", "_whitewater", "_finalize_whitewater",
              "_mix_particle_colors", "_restore_collider_poses", "step_frame",
              "surface_mesh")

    def __init__(self):
        self.ms = collections.defaultdict(float)
        self.calls = collections.Counter()
        self.pressure_iterations = []
        self.scans = []
        self.undo = []

    def wrap(self, owner, name, label=None, sync=True):
        original = getattr(owner, name, None)
        if original is None:
            return
        label = label or name

        def wrapper(*args, **kwargs):
            if sync:
                wp.synchronize_device(DEVICE)
            begin = time.perf_counter()
            out = original(*args, **kwargs)
            if sync:
                wp.synchronize_device(DEVICE)
            self.ms[label] += (time.perf_counter() - begin) * 1000
            self.calls[label] += 1
            if label == "pressure.solve_pcg":
                self.pressure_iterations.append(int(original.__self__.last_iterations))
            return out

        had = name in getattr(owner, "__dict__", {})
        setattr(owner, name, wrapper)
        self.undo.append((owner, name, original, had))

    def install(self):
        solver = session().solver
        self.solver = solver
        for name in self.SOLVER:
            self.wrap(solver, name)
        self.wrap(solver.pressure_solver, "solve_pcg", "pressure.solve_pcg")
        self.wrap(solver.pressure_solver, "build_rhs", "pressure.build_rhs")
        self.wrap(solver.pressure_solver, "build_preconditioner", "pressure.build_preconditioner")
        self.wrap(solver.pressure_solver, "project", "pressure.project")
        self.wrap(solver.particles, "compact", "particles.compact")
        self.wrap(solver.surface, "after_substep", "surface.after_substep")
        self.wrap(type(session()), "step", "session.step")
        self.wrap(bridge, "sync_scene_to_solver", "bridge.sync_scene_to_solver")
        self.wrap(type(session()), "sync_scene", "session.sync_scene")
        original_scan = wp.utils.array_scan

        def counted_scan(src, out, *args, **kwargs):
            self.scans.append((int(src.size), str(src.dtype.__name__)))
            return original_scan(src, out, *args, **kwargs)

        wp.utils.array_scan = counted_scan
        self.undo.append((wp.utils, "array_scan", original_scan, True))

    def remove(self):
        for owner, name, original, had in reversed(self.undo):
            if had:
                setattr(owner, name, original)
            else:
                delattr(owner, name)
        self.undo.clear()


def mode_check():
    for _ in range(2):
        start()
        frame_ms, final = play()
        result["runs"].append({"frame_ms_median": statistics.median(frame_ms), **final})


def mode_stages():
    start()
    play()  # warm-up
    for rep in range(int(CFG["reps"])):
        start()
        plain_ms, final = play()  # untouched timing
        start()
        stages = Stages()
        stages.install()
        try:
            synced_ms, final_synced = play(instrumented_solver=stages.solver)
        finally:
            stages.remove()
        n = len(synced_ms)
        sizes = collections.Counter(s for s, _ in stages.scans)
        result["runs"].append({
            "plain_total_ms_per_frame": sum(plain_ms) / n,
            "synced_total_ms_per_frame": sum(synced_ms) / n,
            "stage_ms_per_frame": {k: v / n for k, v in stages.ms.items()},
            "stage_calls_per_frame": {k: v / n for k, v in stages.calls.items()},
            "pressure_iterations_mean": statistics.fmean(stages.pressure_iterations),
            "pressure_iterations_max": max(stages.pressure_iterations),
            "scans_per_frame": len(stages.scans) / n,
            "scan_sizes": {str(k): v / n for k, v in sorted(sizes.items())},
            "final": final, "final_synced": final_synced,
        })


def mode_kernels():
    start()
    play()
    for rep in range(int(CFG["reps"])):
        start()
        wp.synchronize_device(DEVICE)
        wp.timing_begin(cuda_filter=wp.TIMING_ALL, synchronize=True)
        frame_ms, final = play()
        records = wp.timing_end(synchronize=True)
        total = collections.defaultdict(float)
        count = collections.Counter()
        for record in records:
            total[record.name] += float(record.elapsed)
            count[record.name] += 1
        result["runs"].append({
            "wall_ms_per_frame": statistics.fmean(frame_ms), "final": final,
            "kernel_ms_per_frame": {k: v / len(frame_ms) for k, v in total.items()},
            "kernel_calls_per_frame": {k: v / len(frame_ms) for k, v in count.items()}})


def mode_hostprofile():
    import cProfile
    import pstats

    start()
    play()
    start()
    profiler = cProfile.Profile()
    profiler.enable()
    frame_ms, final = play()
    profiler.disable()
    stats = pstats.Stats(profiler).stats
    rows = []
    for (filename, line, name), (_, calls, own, cumulative, _c) in stats.items():
        rows.append((Path(filename).name, line, name, calls, own * 1000, cumulative * 1000))
    n = len(frame_ms)
    keep = [r for r in rows if r[0] in (
        "rigid_coupling.py", "source_regions.py", "rigid_scene.py", "validation.py")
        or r[2] in ("min", "max", "_amin", "_amax", "reduce")]
    result["runs"].append({"wall_ms_per_frame": sum(frame_ms) / n, "final": final})
    fmt = lambda r: {"file": r[0], "line": r[1], "func": r[2], "calls_per_frame": r[3] / n,
                     "own_ms_per_frame": r[4] / n, "cum_ms_per_frame": r[5] / n}
    result["watched"] = [fmt(r) for r in sorted(keep, key=lambda r: -r[5])[:40]]
    result["top_own"] = [fmt(r) for r in sorted(rows, key=lambda r: -r[4])[:25]]


def mode_hook():
    name = Path(CFG["hook"]).stem
    module = type(sys)(name)
    module.__file__ = CFG["hook"]
    sys.modules[name] = module  # Warp names its kernel module after this
    namespace = module.__dict__
    exec(compile(Path(CFG["hook"]).read_text(encoding="utf-8"), CFG["hook"], "exec"), namespace)
    namespace["run"]({"wp": wp, "bpy": bpy, "cfg": CFG, "result": result, "start": start,
                      "play": play, "session": session, "scene": scene, "fs": fs,
                      "device": DEVICE, "pkg": PKG, "Stages": Stages})


try:
    {"check": mode_check, "stages": mode_stages, "kernels": mode_kernels,
     "hostprofile": mode_hostprofile, "hook": mode_hook}[CFG["mode"]]()
    validate_result(CFG, result)
    result["ok"] = True
except Exception:  # noqa: BLE001
    result["ok"] = False
    result["error"] = traceback.format_exc()
    print(result["error"], flush=True)
out = Path(CFG["out"])
tmp = out.with_suffix(".partial.json")
try:
    tmp.write_text(json.dumps(result, indent=1, default=str, allow_nan=False), encoding="utf-8")
except ValueError:
    result = {"ok": False, "run_id": CFG["run_id"], "error": traceback.format_exc()}
    tmp.write_text(json.dumps(result, indent=1), encoding="utf-8")
tmp.replace(out)
print("HARNESS-DONE", result["ok"], flush=True)
if not result["ok"]:
    raise RuntimeError("benchmark evidence rejected")
