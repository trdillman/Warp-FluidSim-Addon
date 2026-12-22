"""FSPT spec v2, milestone M1 gate G1: live water tracer frame time on a paused dam_break frame.

Run hidden with BLENDER_USER_EXTENSIONS set to a new throwaway directory
before starting Blender, through the Blender Gate scheduler:
    blender -b --factory-startup --python tools/fspt_rt/m1_gate_bench.py -- \
        <repo_root> <blend> <out.json> [--frames-before N] [--hdri NAME] [--scale 0.5]

Steps the simulation N frames, pauses, binds the solver's render SDF, the static
scene, the lamps and a studio HDRI, then renders a scripted 10 s orbit at 1080p
(120 warmup frames, then 300 timed frames). Frame time covers trace, filter,
upscale, tonemap, pack and pinned readback. p95 is by sorted rank.
Writes JSON and PNG frames next to <out.json>; writes nothing inside the repo.
"""
import sys

sys.dont_write_bytecode = True
import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

os.environ.setdefault("FLUIDSIM_WARP_RUNTIME", "1.19")

REPORT = {"spec": "fspt-rt-v2", "milestone": "M1", "gate": "G1"}
G1_BUDGET_MS = 1000.0 / 30.0
WARMUP = 120
TIMED = 300
OUT_W, OUT_H = 1920, 1080


def log(*a):
    print("[M1]", *a, flush=True)


def rank_p(values, q):
    """Percentile by sorted rank (spec v2 timing rules)."""
    s = sorted(values)
    if not s:
        return None
    k = max(0, min(len(s) - 1, int(math.ceil(q / 100.0 * len(s))) - 1))
    return float(s[k])


def summ(ms):
    if not ms:
        return {"n": 0}
    return {"n": len(ms), "mean": float(sum(ms) / len(ms)), "p50": rank_p(ms, 50), "p95": rank_p(ms, 95),
            "p99": rank_p(ms, 99), "max": float(max(ms)), "min": float(min(ms))}


def gpu_info():
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version",
                               "--format=csv,noheader"], capture_output=True, text=True, timeout=10,
                              creationflags=0x08000000 if os.name == "nt" else 0).stdout.strip()
    except Exception as exc:  # noqa: BLE001
        return f"unavailable: {exc}"


def guard_extensions(bpy):
    # FluidSim's loader can call addon_utils.disable(), which calls
    # extensions_refresh(); under --factory-startup that would empty Blender's
    # shared extensions folder. This run never needs that sync.
    import addon_utils
    addon_utils.extensions_refresh = lambda *a, **k: None
    ext = Path(bpy.utils.user_resource("EXTENSIONS"))
    local = ext / ".local"
    compat = ext / ".cache" / "compat.dat"

    def snap():
        n = sum(1 for _ in local.rglob("*")) if local.exists() else 0
        return {"local_count": n, "compat_mtime": compat.stat().st_mtime if compat.exists() else None}
    return snap


def load_hdri(bpy, name):
    base = Path(bpy.utils.system_resource("DATAFILES")) / "studiolights" / "world"
    path = base / f"{name}.exr"
    img = bpy.data.images.load(str(path), check_existing=True)
    from fluidSim_warp_blender51.fspt_rt.scene import _image_pixels
    return _image_pixels(img), str(path)


def save_png(bpy, rgba8, path):
    import numpy as np
    h, w = rgba8.shape[:2]
    img = bpy.data.images.new(Path(path).stem, w, h, alpha=True)
    img.pixels.foreach_set((rgba8.astype(np.float32) / 255.0).ravel())   # rows already bottom-up
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("blend")
    ap.add_argument("out")
    ap.add_argument("--frames-before", type=int, default=60)
    ap.add_argument("--hdri", default="courtyard")
    ap.add_argument("--hdri-strength", type=float, default=1.0)
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--images", type=int, default=4)
    args = ap.parse_args(argv)
    if args.frames_before < 1:
        ap.error("--frames-before must be at least 1")
    return args


def main(args, out):
    import bpy

    isolated = os.environ.get("BLENDER_USER_EXTENSIONS")
    if not isolated or Path(isolated).resolve() != Path(bpy.utils.user_resource("EXTENSIONS")).resolve():
        raise RuntimeError("Set BLENDER_USER_EXTENSIONS to a throwaway directory before launching Blender")
    root, blend = Path(args.root).resolve(), Path(args.blend).resolve()
    REPORT.update({"root": str(root), "blend": str(blend), "gpu": gpu_info(), "blender": bpy.app.version_string,
                   "args": vars(args)})
    sys.path.insert(0, str(root))
    snap = guard_extensions(bpy)
    globals()["_ext_snap"] = snap
    REPORT["ext_guard_before"] = snap()
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    from tools.repo_addon_loader import enable_repo_addon
    enable_repo_addon(str(root), default_set=False, persistent=False)

    import numpy as np
    import warp as wp
    from fluidSim_warp_blender51.blender import scene_bridge
    from fluidSim_warp_blender51.fspt_rt import scene as S
    from fluidSim_warp_blender51.fspt_rt.lights import EnvSpec
    from fluidSim_warp_blender51.fspt_rt.tracer import CameraSpec, TracerSettings, WaterTracer
    REPORT["warp"] = wp.config.version

    scene = bpy.context.scene
    scene.fluidsim.live = False
    # read the static scene before the solver publishes anything
    depsgraph = bpy.context.evaluated_depsgraph_get()
    static = S.collect_static(depsgraph)
    lamps = S.collect_lamps(depsgraph)
    water = S.collect_water(scene)
    cam0 = S.collect_camera(scene)

    scene.frame_set(scene.frame_start)
    scene_bridge.release_session(scene)
    sess = scene_bridge.initialize_session(scene)
    if not sess or not sess.solver or sess.error:
        raise RuntimeError(f"init failed: {getattr(sess, 'error', None)}")
    for i in range(args.frames_before):
        scene.frame_set(scene.frame_start + i)
        scene_bridge.step_frame(scene, sess, write_cache=False, refresh_pending=False,
                                timeline_frame=scene.frame_current, publish_outputs=False)
        if sess.error:
            raise RuntimeError(sess.error)
    solver = sess.solver
    dev = wp.get_device(str(solver.settings.device))
    wp.synchronize_device(dev)
    log("paused after", args.frames_before, "frames on", dev)

    pixels, hdri_path = load_hdri(bpy, args.hdri)
    world = S.collect_world(scene)
    env = EnvSpec(image=pixels, strength=args.hdri_strength, rot_z=world.rot_z)

    tr = WaterTracer(dev, OUT_W, OUT_H, TracerSettings(internal_scale=args.scale))
    tr.set_static(static)
    tr.set_world(env, lamps)
    tr.set_water(water)
    snap_sdf = tr.bind_render_sdf(solver.surface)
    lo = np.asarray(snap_sdf.bounds_lo)
    hi = np.asarray(snap_sdf.bounds_hi)
    REPORT["scene"] = {
        "static_triangles": int(len(static.tris)), "materials": len(static.materials),
        "lamps": [{"kind": int(lamp.kind), "strength": float(lamp.strength)} for lamp in lamps],
        "hdri": hdri_path, "hdri_size": list(pixels.shape[:2]), "water": vars(water),
        "sdf_active_leaves": int(snap_sdf.active_leaves), "sdf_voxel_size": float(snap_sdf.voxel_size),
        "sdf_scale": float(snap_sdf.grid.scale), "sdf_bounds": [lo.tolist(), hi.tolist()],
        "internal": [tr.w, tr.h], "output": [OUT_W, OUT_H],
        "particles": int(solver.stats.active_particles),
    }

    # Orbit around the water, keeping the demo camera's height and distance.
    c = 0.5 * (lo + hi)
    o0 = np.asarray(cam0.origin)
    rad = float(np.linalg.norm((o0 - c)[:2]))
    height = float(o0[2] - c[2])
    phase0 = math.atan2(o0[1] - c[1], o0[0] - c[0])
    fov = cam0.fov_x if cam0.fov_x > 0 else math.radians(50.0)

    def orbit_cam(k, n):
        a = phase0 + 2.0 * math.pi * k / n
        o = c + np.array([rad * math.cos(a), rad * math.sin(a), height])
        return CameraSpec.look_at(o, c, fov)

    REPORT["orbit"] = {"centre": c.tolist(), "radius": rad, "height": height, "fov_x_deg": math.degrees(fov),
                       "frames": TIMED, "warmup": WARMUP, "seconds": TIMED / 30.0}

    log("compile + warmup")
    t_c = time.perf_counter()
    tr.render(orbit_cam(0, TIMED))
    wp.synchronize_device(dev)
    REPORT["first_frame_ms"] = (time.perf_counter() - t_c) * 1000.0
    for k in range(WARMUP):
        tr.render(orbit_cam(k, WARMUP))
        wp.synchronize_device(dev)

    log("timed orbit")
    frame_ms = []
    shots = set(int(round(i * TIMED / max(args.images, 1))) for i in range(max(args.images, 1)))
    for k in range(TIMED):
        cam = orbit_cam(k, TIMED)
        wp.synchronize_device(dev)
        t0 = time.perf_counter()
        tr.render(cam)
        wp.synchronize_device(dev)
        frame_ms.append((time.perf_counter() - t0) * 1000.0)
        if k in shots:
            save_png(bpy, tr.rgba8().copy(), out.with_name(f"{out.stem}_orbit{k:03d}.png"))
    REPORT["frame_ms"] = summ(frame_ms)
    REPORT["frame_ms_raw"] = [round(x, 3) for x in frame_ms]

    stages = {"trace": [], "filter": [], "pack": [], "readback": [], "total": []}
    for k in range(60):
        t = tr.timed_render(orbit_cam(k * 5, TIMED))
        for name in stages:
            stages[name].append(t[name])
    REPORT["stage_ms"] = {k: summ(v[10:]) for k, v in stages.items()}

    # demo camera view for a look
    tr.render(cam0)
    wp.synchronize_device(dev)
    save_png(bpy, tr.rgba8().copy(), out.with_name(f"{out.stem}_democam.png"))

    p95 = REPORT["frame_ms"]["p95"]
    REPORT["g1"] = {"budget_ms": G1_BUDGET_MS, "p95_ms": p95, "pass": bool(p95 is not None and p95 <= G1_BUDGET_MS)}
    log("G1 p95", p95, "pass" if REPORT["g1"]["pass"] else "FAIL")
    scene_bridge.release_session(scene)


def run(args):
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        main(args, out_path)
        REPORT["status"] = "ok" if REPORT["g1"]["pass"] else "failed"
    except Exception:  # noqa: BLE001
        REPORT["status"] = "error"
        REPORT["traceback"] = traceback.format_exc()
        log(REPORT["traceback"])
    if "_ext_snap" in globals():
        REPORT["ext_guard_after"] = _ext_snap()  # noqa: F821
    out_path.write_text(json.dumps(REPORT, indent=2, default=str), encoding="utf-8")
    log("M1-DONE", REPORT["status"])
    return 0 if REPORT["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(run(parse_args()))
