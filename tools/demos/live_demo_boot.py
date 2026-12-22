"""Runs inside Blender for tools/demos/live_demo.py: set the demo up and press Play.

It checks the add-on that loaded is the one installed in the temporary profile,
switches Live Simulation on, cache playback off, the Liquid Deck on, frames the
viewport and starts the timeline. It then writes a small status file every few
seconds so a run can be checked without watching the window.
"""

import json
import os
import sys
import time
import traceback
from pathlib import Path

import addon_utils
import bpy

CONFIG = json.loads(Path(os.environ["FLUIDSIM_LIVE_DEMO_CONFIG"]).read_text(encoding="utf-8"))
REPORT = Path(CONFIG["report"])
WARP_PATH = Path(CONFIG["warp_path"])
# A Warp already installed in Blender's own site-packages would win. Put the
# runtime's copy first.
if WARP_PATH.is_dir() and str(WARP_PATH) not in sys.path[:1]:
    sys.path.insert(0, str(WARP_PATH))
PROFILE = Path(CONFIG["profile"]).resolve()
HEARTBEAT_SECONDS = 5.0
MAX_WAIT_FOR_WINDOW = 60.0

status = {"stage": "start", "ok": False, "demo": CONFIG["demo"], "heartbeats": 0}
state = {"started": time.time(), "playing": False}


def write():
    status["updated"] = time.strftime("%H:%M:%S")
    # Write a whole file beside the report, then swap it in, so a reader never sees half a file.
    temporary = REPORT.with_name(REPORT.name + ".tmp")
    try:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(json.dumps(status, indent=2, default=str), encoding="utf-8")
        os.replace(temporary, REPORT)
    except OSError as exc:
        # Do not lose the diagnostic silently: say so in Blender's console, once.
        if not state.get("write_failed"):
            state["write_failed"] = True
            print(f"FLUIDSIM-LIVE-DEMO could not write {REPORT}: {exc!r}", flush=True)


def find_addon_module():
    suffix = "." + CONFIG["extension_id"]
    for addon in bpy.context.preferences.addons:
        if addon.module.endswith(suffix) or addon.module == CONFIG["extension_id"]:
            return addon.module
    return None


def view_area():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                region = next((r for r in area.regions if r.type == "WINDOW"), None)
                if region is not None:
                    return window, area, region
    return None


def pick_shading(space, wanted):
    """Blender 5.2 rejects some shading names its own enum list still shows, so try in order."""
    tried = []
    for name in dict.fromkeys([wanted, "RENDERED", "SOLID"]):
        try:
            space.shading.type = name
            status["shading"] = name
            if name != wanted:
                status["shading_note"] = f"{wanted} was refused; using {name}"
            return name
        except TypeError as exc:
            tried.append(f"{name}: {exc}")
    raise RuntimeError("no viewport shading accepted: " + "; ".join(tried))


def check_warp():
    """Fail loudly unless the runtime's Warp (not Blender's own older one) is the one loaded."""
    import warp
    status["warp_version"] = getattr(warp, "__version__", None)
    status["warp_file"] = str(getattr(warp, "__file__", ""))
    loaded = Path(status["warp_file"]).resolve()
    if WARP_PATH.resolve() not in loaded.parents:
        raise RuntimeError(
            f"Warp {status['warp_version']} loaded from {loaded}, not from the launcher's "
            f"copy in {WARP_PATH}")
    expected = CONFIG.get("warp_version")
    if expected and status["warp_version"] != expected:
        raise RuntimeError(f"Warp {status['warp_version']} loaded, expected {expected}")
    print(f"FLUIDSIM-LIVE-DEMO Warp {status['warp_version']} from {loaded}", flush=True)


def prepare(window, area, region):
    module_name = find_addon_module()
    status["addon_module"] = module_name
    module = __import__(module_name, fromlist=["x"]) if module_name else None
    path = Path(getattr(module, "__file__", "") or "").resolve() if module else None
    status["addon_path"] = str(path) if path else None
    # The add-on that loaded must be the fresh copy in this temporary profile.
    status["addon_in_temp_profile"] = bool(path) and PROFILE in path.parents
    if not status["addon_in_temp_profile"]:
        raise RuntimeError(f"add-on loaded from {path}, not from the launch profile")
    try:
        version = __import__(module_name + ".version", fromlist=["x"])
        status["fluidsim_version"] = version.VERSION_STRING
    except Exception as exc:  # noqa: BLE001
        status["fluidsim_version"] = f"unknown ({exc!r})"
    for key, value in CONFIG["expected_env"].items():
        status.setdefault("env", {})[key] = os.environ.get(key)
        if os.environ.get(key) != value:
            raise RuntimeError(f"{key} must be {value!r} for this demo")
    if CONFIG["expected_env"].get("FLUIDSIM_SURFACE_BACKEND") == "nets":
        # The variable alone is not enough: an older Warp quietly falls back to another mesh.
        surface = __import__(module_name + ".sim.surface", fromlist=["x"])
        status["surface_nets_available"] = bool(surface.SURFACE_NETS_AVAILABLE)
        if not surface.SURFACE_NETS_AVAILABLE:
            raise RuntimeError("this demo needs the Surface Nets backend, which the installed Warp does not provide")

    check_warp()
    prefs = bpy.context.preferences.addons[module_name].preferences
    if hasattr(prefs, "deck_mode"):
        prefs.deck_mode = "ON"
    scene = bpy.context.scene
    fs = scene.fluidsim
    # Real-time solver only: no cache writing, no cache replay.
    fs.cache_enabled = False
    fs.cache_playback_enabled = False
    fs.deck_shown = True
    status["scene"] = scene.name
    status["frame_start"] = scene.frame_start
    status["frame_end"] = scene.frame_end

    # Glass in the render, solid in the viewport: draw those colliders as wire so the liquid shows.
    wired = []
    for name in CONFIG["viewport_wire"]:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            obj.display_type = "WIRE"
            wired.append(name)
    status["viewport_wire"] = wired
    space = area.spaces.active
    space.shading.type = pick_shading(space, CONFIG["shading"])
    space.show_region_ui = True
    if CONFIG["camera_view"] and scene.camera is not None:
        space.region_3d.view_perspective = "CAMERA"
    if CONFIG.get("quality"):
        # The tier writes its real-world cell size and everything that follows from it.
        tiers = __import__(module_name + ".blender.quality_tiers", fromlist=["x"])
        fs.quality = CONFIG["quality"]
        tiers.apply_tier(scene)
        status["quality"] = fs.quality
        status["quality_summary"] = tiers.tier_summary(scene)
        status["quality_notice"] = tiers.tier_notice(scene)
    scene.frame_set(scene.frame_start)
    fs.live = True
    # Turning Live on initializes the solver; a failure is only recorded in the status text.
    bridge = __import__(module_name + ".blender.scene_bridge", fromlist=["x"])
    session_error = str(getattr(bridge.session(), "error", "") or "")
    text = (fs.status or "").lower()
    if not fs.live or session_error or "fail" in text or "refused" in text:
        raise RuntimeError(f"Live Simulation did not start: {session_error or fs.status!r}")
    status["live"] = bool(fs.live)
    status["cache_playback_enabled"] = bool(fs.cache_playback_enabled)
    status["deck_shown"] = bool(fs.deck_shown)
    status["deck_mode"] = getattr(prefs, "deck_mode", None)
    with bpy.context.temp_override(window=window, area=area, region=region):
        bpy.ops.screen.animation_play()
    state["playing"] = True
    status["stage"] = "playing"
    status["ok"] = bool(fs.live) and not fs.cache_playback_enabled and fs.deck_shown


def read_runtime_facts():
    """Which mesher the running solver uses and where kernels are cached (read only)."""
    try:
        bridge = sys.modules[f"{status.get('addon_module')}.blender.scene_bridge"]
        status["surface_backend"] = bridge.session().solver.surface.render_extractor.backend
        status["warp_kernel_cache"] = str(sys.modules["warp"].config.kernel_cache_dir)
    except (AttributeError, KeyError) as exc:
        status["runtime_facts_error"] = repr(exc)
    else:
        status.pop("runtime_facts_error", None)


def heartbeat():
    scene = bpy.context.scene
    fs = scene.fluidsim
    status["heartbeats"] += 1
    read_runtime_facts()
    status["frame_current"] = scene.frame_current
    status["is_playing"] = bool(bpy.context.screen.is_animation_playing)
    status["particles"] = int(fs.stat_particles)
    status["step_ms"] = float(fs.stat_step_ms)
    status["fluidsim_status"] = fs.status
    status["live"] = bool(fs.live)
    status["cache_playback_enabled"] = bool(fs.cache_playback_enabled)
    status["deck_shown"] = bool(fs.deck_shown)
    status["elapsed_s"] = round(time.time() - state["started"], 1)
    # Health is recomputed every beat: the solver switches Live off when a step
    # fails, while the timeline can keep running.
    failed = "fail" in (fs.status or "").lower() or "error" in (fs.status or "").lower()
    if not fs.live or failed:
        status["stage"] = "live_stopped"
        status["ok"] = False
    else:
        status["stage"] = "playing" if status["is_playing"] else "paused"
        status["ok"] = bool(not fs.cache_playback_enabled and fs.deck_shown)
    frames = status.setdefault("frames_seen", [])
    if not frames or frames[-1] != scene.frame_current:
        frames.append(scene.frame_current)
        del frames[:-200]
    write()


def tick():
    try:
        if not state["playing"]:
            found = view_area()
            if found is None:
                if time.time() - state["started"] > MAX_WAIT_FOR_WINDOW:
                    raise RuntimeError("no 3D Viewport appeared")
                return 1.0
            prepare(*found)
            state["playing_since"] = time.time()
            write()
            return 2.0
        heartbeat()
        limit = CONFIG.get("quit_after_s")
        if limit and time.time() - state["playing_since"] >= limit:
            print("FLUIDSIM-LIVE-DEMO closing Blender as asked", flush=True)
            bpy.ops.wm.quit_blender()
            return None
    except Exception as exc:  # noqa: BLE001
        status["stage"] = "error"
        status["ok"] = False
        status["error"] = repr(exc)
        status["traceback"] = traceback.format_exc()
        write()
        print("FLUIDSIM-LIVE-DEMO ERROR", status["error"], flush=True)
        return None
    return HEARTBEAT_SECONDS


addon_utils.modules_refresh()
bpy.app.timers.register(tick, first_interval=2.0, persistent=True)
print("FLUIDSIM-LIVE-DEMO armed for", CONFIG["demo"], flush=True)
