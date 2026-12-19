"""Live and cache playback policy for Blender timeline events.

This module owns timeline interpretation, live/cache selection, pre-playback
admission, re-entry and render-restore suppression, and the two persistent
playback handlers.  The Solver Session remains the owner of direct scene
synchronization, stepping, reset, error storage, and teardown.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass

import bpy

from . import surface_publication
from .scene_access import scene_identity

_handlers = getattr(getattr(bpy, "app", None), "handlers", None)
persistent = getattr(_handlers, "persistent", lambda fn: fn)

_IN_FRAME_HANDLER = False
_SUPPRESS_FRAME_HANDLERS = 0
_RENDER_RESTORE_FRAME = None
# Solver frame when the render job started. Frame changes during the job must
# not clear it; render-end copies it onto the one-shot restore.
_RENDER_SOLVER_FRAME = None
_ARMED_SOLVER_FRAME = None
_IN_MODE_TRANSITION = False
_CACHE_CURSORS = {}
_CACHE_OUTPUT_SETTINGS = {}

# The Solver Session is a process singleton, so a bake in one scene owns it
# for every scene: Live in any other scene must not admit, step or reset it.
_BAKE_ELSEWHERE_MESSAGE = (
    "A Production Bake is running in another scene - Live Playback is "
    "unavailable until it finishes")

_ACTIVE_BAKE_STATUSES = frozenset({
    "PREFLIGHT",
    "INITIALIZING",
    "RUNNING",
    "CANCELLING",
})


@dataclass(frozen=True)
class ActivitySnapshot(Mapping):
    """One activity model compatible with both Properties UI and legacy callers."""

    state: str
    label: str
    detail: str
    icon: str
    busy: bool = False
    progress: float = 0.0
    id: str = "IDLE"
    owns_scene: bool = False
    bake_status: str = "IDLE"

    def _mapping(self):
        return {
            "id": self.id,
            "label": self.label,
            "icon": self.icon,
            "owns_scene": self.owns_scene,
            "bake_status": self.bake_status,
            "state": self.state,
            "detail": self.detail,
            "busy": self.busy,
            "progress": self.progress,
        }

    def __getitem__(self, key):
        return self._mapping()[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._mapping())

    def __len__(self) -> int:
        return len(self._mapping())


def activity_snapshot(
        scene, *, owns_scene=None,
        is_animation_playing: bool = False) -> ActivitySnapshot:
    """Return the single public FluidSim activity state for ``scene``.

    Raw live/cache flags remain transport details.  The snapshot is deliberately
    side-effect free so Scene Properties, the viewport launcher, reports, and
    tests consume the same precedence rules.
    """
    fs = getattr(scene, "fluidsim", None) if scene is not None else None
    if fs is None:
        return ActivitySnapshot(
            "IDLE", "Idle", "", "PAUSE", id="IDLE",
            owns_scene=False, bake_status="IDLE")
    if owns_scene is None:
        try:
            owns_scene = bool(_bridge().session().owns_scene(scene))
        except Exception:
            owns_scene = False
    from . import production_bake

    bake_status = str(getattr(fs, "bake_status", "IDLE") or "IDLE")
    controller = production_bake.active_bake(scene)
    if controller is not None and production_bake.bake_is_active(scene):
        status = controller.status
        if status is production_bake.BakeStatus.CANCELLING:
            return ActivitySnapshot(
                "CANCELLING", "Cancelling Bake", str(controller.message),
                "CANCEL", True, float(controller.progress),
                "PRODUCTION_BAKE", bool(owns_scene), status.value)
        label = "Baking" if status is production_bake.BakeStatus.RUNNING else "Preparing Bake"
        return ActivitySnapshot(
            "BAKING", label, str(controller.message), "RENDER_ANIMATION",
            True, float(controller.progress), "PRODUCTION_BAKE",
            bool(owns_scene), status.value)
    if bake_status in _ACTIVE_BAKE_STATUSES:
        return ActivitySnapshot(
            "CANCELLING" if bake_status == "CANCELLING" else "BAKING",
            "Cancelling Bake" if bake_status == "CANCELLING" else "Production Bake",
            str(getattr(fs, "bake_message", "")),
            "CANCEL" if bake_status == "CANCELLING" else "RENDER_ANIMATION",
            True, float(getattr(fs, "bake_progress", 0.0)),
            "PRODUCTION_BAKE", bool(owns_scene), bake_status)
    if bool(getattr(fs, "cache_playback_enabled", False)):
        return ActivitySnapshot(
            "CACHE_PLAYBACK",
            "Playing Cache" if is_animation_playing else "Cache Playback Ready",
            str(getattr(fs, "status", "")), "PLAY", bool(is_animation_playing),
            0.0, "CACHE_PLAYBACK", bool(owns_scene), bake_status)
    if bool(getattr(fs, "live", False)):
        return ActivitySnapshot(
            "LIVE_PLAYING" if is_animation_playing else "LIVE_READY",
            "Playing Live" if is_animation_playing else "Live Ready",
            str(getattr(fs, "status", "")), "PLAY", bool(is_animation_playing),
            0.0, "LIVE_PREVIEW", bool(owns_scene), bake_status)
    detail = str(getattr(fs, "bake_message", ""))
    progress = float(getattr(fs, "bake_progress", 0.0))
    if bake_status == "COMPLETE":
        return ActivitySnapshot(
            "COMPLETE", "Bake Complete", detail, "CHECKMARK", False, progress,
            "IDLE", bool(owns_scene), bake_status)
    if bake_status == "FAILED":
        return ActivitySnapshot(
            "FAILED", "Bake Failed", detail, "ERROR", False, progress,
            "IDLE", bool(owns_scene), bake_status)
    if bake_status == "CANCELLED":
        return ActivitySnapshot(
            "IDLE", "Bake Cancelled", detail, "CANCEL", False, progress,
            "IDLE", bool(owns_scene), bake_status)
    return ActivitySnapshot(
        "IDLE", "Idle", str(getattr(fs, "status", "")), "PAUSE",
        id="IDLE", owns_scene=bool(owns_scene), bake_status=bake_status)


_CACHE_SCENE_KEY_MESSAGE = (
    "Cache frame {frame} was baked from different scene settings "
    "(cache {baked}, scene {current}). Re-bake the cache, or restore the "
    "settings it was baked with."
)


def _bridge():
    # Lazy at the Blender seam: scene_bridge owns the singleton Solver Session
    # and imports this module only from adapter entry points.
    from . import scene_bridge

    return scene_bridge


def in_frame_handler() -> bool:
    """Whether the playback callback currently owns Blender evaluation."""
    return _IN_FRAME_HANDLER


@contextmanager
def suppress_frame_handlers():
    """Suppress nested timeline delivery while an owned sequential runner acts."""
    global _SUPPRESS_FRAME_HANDLERS
    _SUPPRESS_FRAME_HANDLERS += 1
    try:
        yield
    finally:
        _SUPPRESS_FRAME_HANDLERS -= 1


@contextmanager
def suppress_mode_transitions():
    """Suppress live/cache-playback mode side effects during a bulk field write.

    Migration copies persisted settings with ``setattr``, which fires the RNA
    update callbacks in real Blender. Copying ``live`` (or
    ``cache_playback_enabled``) would otherwise route through
    ``set_live_enabled``/``set_cache_playback_enabled`` and spawn a Solver
    Session mid-load — before object transforms are evaluated — binding the
    scene to a bogus unit-cube domain. Migration is state restoration, not a
    user action, so its writes must not drive live transitions; both mode
    functions already early-return while ``_IN_MODE_TRANSITION`` is set.
    """
    global _IN_MODE_TRANSITION
    previous = _IN_MODE_TRANSITION
    _IN_MODE_TRANSITION = True
    try:
        yield
    finally:
        _IN_MODE_TRANSITION = previous


def prepare_live_preview(scene, *, depsgraph=None, allow_restart=False):
    """Make the owned simulation ready without starting GUI playback."""
    from . import pending_settings, production_bake

    sess = _bridge().session()
    if production_bake.bake_is_active(scene):
        raise RuntimeError("Production Bake owns this scene")
    if sess.active and not sess.owns_scene(scene):
        raise RuntimeError("Another scene owns the solver; release it from that scene first")
    previous_cache_mode = bool(getattr(scene.fluidsim, "cache_playback_enabled", False))
    with suppress_mode_transitions():
        scene.fluidsim.cache_playback_enabled = False
    try:
        if not sess.owns_scene(scene):
            pending_settings.apply_changes(
                scene, depsgraph=depsgraph, allow_restart=True, force_restart=True)
        else:
            pending_settings.apply_changes(scene, depsgraph=depsgraph, allow_restart=allow_restart)
    except Exception:
        with suppress_mode_transitions():
            scene.fluidsim.cache_playback_enabled = previous_cache_mode
        raise
    if previous_cache_mode:
        surface_publication.invalidate_surfaces(
            scene, source=surface_publication.SurfaceSource.CACHE)


def arm_timeline_playback(scene, *, depsgraph=None):
    """Make Blender's own Play the preview: arm, admit, and apply safe edits.

    There is no separate Preview step.  Pressing Play (spacebar, timeline, or
    the panel's Play button) on a scene with a domain or an armed cache drives
    the simulation.  Edits that would discard progress stay pending and apply
    on rewind or through Apply Changes; everything else applies here.
    """
    from . import pending_settings, production_bake
    from .scene_access import active_domain_object

    fs = getattr(scene, "fluidsim", None) if scene is not None else None
    if fs is None or production_bake.bake_is_active(scene):
        return
    cache_mode = bool(getattr(fs, "cache_playback_enabled", False))
    if not fs.live:
        if not cache_mode and active_domain_object(scene) is None:
            return
        sess = _bridge().session()
        if not cache_mode and sess.active and not sess.owns_scene(scene):
            fs.status = "Another scene owns the solver; release it from that scene first"
            return
        with suppress_mode_transitions():
            fs.live = True
        fs.status = "Playing"
    if cache_mode:
        return
    ensure_session_before_frames(scene, "playback")
    sess = _bridge().session()
    if not sess.owns_scene(scene):
        return
    try:
        if pending_settings.changes_require_restart(scene):
            fs.status = "Edits pending: rewind to the start frame or Apply Changes to use them"
            return
        pending_settings.apply_changes(scene, depsgraph=depsgraph)
    except Exception as exc:  # noqa: BLE001 - never break playback
        sess.set_error(scene, repr(exc))
        fs.status = f"Pending changes could not apply: {exc}"


def stop_revoked_effects(scene):
    """Stop the solver running effect code whose trust was just revoked.

    Ordinary effect edits never pause playback; revoked trust is the exception
    because the admitted stack would keep executing that code.  Releasing the
    session means the next Play re-admits, and admission refuses untrusted
    effects with an actionable message.
    """
    sess = _bridge().session()
    fs = scene.fluidsim
    if not sess.owns_scene(scene) or getattr(fs, "cache_playback_enabled", False):
        return
    manager = getattr(bpy.context, "window_manager", None)
    for window in getattr(manager, "windows", ()):
        if window.scene == scene and window.screen.is_animation_playing:
            try:
                with bpy.context.temp_override(window=window, screen=window.screen):
                    bpy.ops.screen.animation_cancel(restore_frame=False)
            except RuntimeError as exc:
                print(f"FluidSim: timeline could not pause: {exc}")
    with suppress_mode_transitions():
        fs.live = False
    sess.release(scene)
    fs.status = ("Stopped: a running effect is no longer trusted. "
                 "Trust or remove it, then press Play")


def prepare_cache_preview(scene):
    """Validate the requested frame before handing the scene to cache playback."""
    from ..io import cache
    from . import production_bake

    sess = _bridge().session()
    if production_bake.bake_is_active(scene):
        raise RuntimeError("Production Bake owns this scene")
    if sess.active and not sess.owns_scene(scene):
        raise RuntimeError("Another scene owns the solver; release it from that scene first")
    base = bpy.path.abspath(scene.fluidsim.cache_path)
    frame = int(scene.frame_current)
    if getattr(scene.fluidsim, "cache_use_custom_range", False):
        start, end = cache.resolve_frame_range(
            scene, use_custom=True, frame_start=scene.fluidsim.cache_frame_start,
            frame_end=scene.fluidsim.cache_frame_end)
        if not start <= frame <= end:
            raise FileNotFoundError(f"Cache frame {frame} is outside playback range {start}-{end}")
    data = cache.read_frame(base, frame)
    if data is None:
        raise FileNotFoundError(f"Cache frame {frame} is missing or corrupt in {base}")
    _check_cache_scene_key(scene, data)
    if not set_cache_playback_enabled(scene, True):
        raise RuntimeError(scene.fluidsim.status)
    with suppress_mode_transitions():
        scene.fluidsim.cache_playback_enabled = True
    play_cache_frame(sess, scene, frame)


def set_live_enabled(scene, enabled: bool):
    """Apply the characterized live enable/disable transition."""
    global _IN_MODE_TRANSITION
    if _IN_MODE_TRANSITION:
        return True
    if _IN_FRAME_HANDLER:
        # fs.live writes from the handler invoke the RNA callback inline.  The
        # outer handler owns teardown and must not allocate or touch IDs again.
        return
    sess = _bridge().session()
    fs = scene.fluidsim
    if enabled:
        from . import production_bake

        if production_bake.bake_is_active(scene):
            _IN_MODE_TRANSITION = True
            try:
                fs.live = False
            finally:
                _IN_MODE_TRANSITION = False
            fs.status = "Production Bake is active - Live Playback is unavailable"
            return False
    if enabled:
        if getattr(fs, "cache_playback_enabled", False):
            fs.status = "Cache playback enabled - press play"
        elif not sess.owns_scene(scene):
            if production_bake.any_bake_active():
                _IN_MODE_TRANSITION = True
                try:
                    fs.live = False
                finally:
                    _IN_MODE_TRANSITION = False
                fs.status = _BAKE_ELSEWHERE_MESSAGE
                return False
            from ..runtime.warp_runtime import prewarm_simulation_kernels

            prewarm_simulation_kernels()
            sess.initialize(scene)
            fs.status = "Live simulation enabled - press play"
        else:
            fs.status = "Live simulation enabled - press play"
    else:
        fs.status = "Live simulation disabled"
    return True



def set_cache_playback_enabled(scene, enabled: bool):
    """Apply the characterized mutually-exclusive cache playback transition."""
    global _IN_MODE_TRANSITION
    if _IN_MODE_TRANSITION:
        return True
    sess = _bridge().session()
    fs = scene.fluidsim
    if enabled:
        from . import production_bake

        if production_bake.bake_is_active(scene):
            _IN_MODE_TRANSITION = True
            try:
                fs.cache_playback_enabled = False
            finally:
                _IN_MODE_TRANSITION = False
            fs.status = "Production Bake is active - Cache Playback is unavailable"
            return False
        if sess.active and not sess.owns_scene(scene):
            _IN_MODE_TRANSITION = True
            try:
                fs.cache_playback_enabled = False
            finally:
                _IN_MODE_TRANSITION = False
            fs.status = (
                "Another scene owns the live solver - release or switch that "
                "scene before enabling Cache Playback")
            return False
    if enabled:
        sess.release(scene)
    surface_publication.invalidate_surfaces(scene)
    _CACHE_CURSORS.pop(scene_identity(scene), None)
    _CACHE_OUTPUT_SETTINGS.pop(scene_identity(scene), None)
    if getattr(fs, "live", False):
        if enabled:
            fs.status = "Cache playback enabled - press play"
        else:
            set_live_enabled(scene, True)
    return True


def clear_cache_cursors(cache_path=None, *, first_frame=None):
    """Retire cache playback positions and surfaces, optionally by root and frame."""
    if cache_path is None:
        _CACHE_CURSORS.clear()
        _CACHE_OUTPUT_SETTINGS.clear()
        surface_publication.invalidate_surfaces(source=surface_publication.SurfaceSource.CACHE)
        return

    root = surface_publication.cache_root_token(cache_path)
    for scene_key, (path, frame, *_) in tuple(_CACHE_OUTPUT_SETTINGS.items()):
        affected = first_frame is None or frame >= first_frame
        if affected and surface_publication.cache_root_token(path) == root:
            _CACHE_CURSORS.pop(scene_key, None)
            _CACHE_OUTPUT_SETTINGS.pop(scene_key, None)
    surface_publication.invalidate_cache_surfaces(root, first_frame=first_frame)


def _cache_output_settings(scene, *, frame=None):
    """Settings that change cached geometry or its per-point attributes.

    Material/radius/render visibility and the exclusive liquid display mode
    reuse retained geometry. These changes require the verified frame again.
    """
    from .scene_access import active_domain_settings

    fs = scene.fluidsim
    domain = active_domain_settings(scene)
    fields = (
        "particle_display_fraction", "whitewater_display_fraction",
        "surface_attribute_mode", "particle_attribute_mode",
        "whitewater_attribute_mode", "whitewater_output_mode", "show_whitewater",
    )
    return (
        bpy.path.abspath(fs.cache_path),
        int(scene.frame_current if frame is None else frame),
        tuple(getattr(fs, name, None) for name in fields),
        bool(getattr(domain, "whitewater_enabled", False)),
    )


def refresh_current_cache_output(scene) -> None:
    """Refresh paused cache edits without admitting or stepping a solver.

    Geometry changes bypass the same-frame playback cursor. Ordinary material,
    radius and visibility edits stay metadata-only; the previous signature is
    replaced only after the verified read and publication succeed.
    """
    from . import output_publication

    identity = scene_identity(scene)
    if _CACHE_OUTPUT_SETTINGS.get(identity) == _cache_output_settings(scene):
        publication = output_publication.refresh_existing_output_settings(scene)
        warning = str(getattr(publication, "warning", "") or "")
        if warning:
            _bridge().session().set_error(scene, warning)
            scene.fluidsim.status = warning
        return
    play_cache_frame(_bridge().session(), scene)
    _CACHE_CURSORS[identity] = int(scene.frame_current)


def _check_cache_scene_key(scene, frame_data):
    """Refuse cache data stamped for materially different scene settings.

    Compares the settings signature, not the full scene key: the scene key
    also hashes source transforms and evaluated geometry at the bake's
    reference frame, so an animated collider or emitter made every other
    frame of its own bake look foreign. ``read_frame`` has already checked
    the frame's stamp against the manifest, so no second metadata read is
    needed per frame (REVIEW-022).
    """
    import numpy as np

    frame = int(frame_data.get("frame", -1))
    baked = (str(np.asarray(frame_data["settings_signature"]).item())
             if "settings_signature" in frame_data else "")
    if not baked:
        return
    from . import cache_identity

    current = cache_identity.settings_signature(scene)
    if baked == current or baked in cache_identity.legacy_settings_signatures(scene):
        return
    raise ValueError(_CACHE_SCENE_KEY_MESSAGE.format(
        frame=frame, baked=baked[:12], current=current[:12]))


def play_cache_frame(sess, scene, frame=None):
    """Publish one cached frame without initializing or stepping a solver."""
    import numpy as np

    from ..io import cache
    from . import output_publication

    fs = scene.fluidsim
    frame = int(scene.frame_current if frame is None else frame)
    if getattr(fs, "cache_use_custom_range", False):
        start, end = cache.resolve_frame_range(
            scene,
            use_custom=True,
            frame_start=fs.cache_frame_start,
            frame_end=fs.cache_frame_end,
        )
        if frame < start or frame > end:
            raise FileNotFoundError(
                f"Cache frame {frame} is outside playback range {start}-{end}")
    base = bpy.path.abspath(fs.cache_path)
    frame_data = cache.read_frame(base, frame)
    if frame_data is None:
        raise FileNotFoundError(
            f"Cache frame {frame} is missing or corrupt in {base}")
    _check_cache_scene_key(scene, frame_data)
    publication = output_publication.update_outputs_from_cache_frame(
        scene, frame_data
    )
    fs.stat_particles = len(frame_data.get("positions", ()))
    fs.stat_whitewater = len(frame_data.get("whitewater", ()))

    def scalar(key, default=0):
        value = frame_data.get(key, default)
        return value.item() if hasattr(value, "item") else value

    fs.stat_whitewater_required = int(scalar("whitewater_required"))
    fs.stat_whitewater_admitted = int(scalar("whitewater_admitted"))
    fs.stat_whitewater_dropped = int(scalar("whitewater_dropped"))
    fs.stat_whitewater_policy = str(
        scalar("whitewater_policy", "UNAVAILABLE_OLD_CACHE"))
    fs.stat_whitewater_status = str(
        scalar("whitewater_status", "UNAVAILABLE_OLD_CACHE"))
    type_values = frame_data.get("whitewater_type")
    if type_values is None:
        fs.stat_whitewater_foam = 0
        fs.stat_whitewater_bubbles = 0
        fs.stat_whitewater_spray = 0
        fs.stat_whitewater_invalid_types = fs.stat_whitewater
    else:
        values = np.asarray(type_values, dtype=np.int32)
        fs.stat_whitewater_foam = int(np.count_nonzero(values == 0))
        fs.stat_whitewater_bubbles = int(np.count_nonzero(values == 1))
        fs.stat_whitewater_spray = int(np.count_nonzero(values == 2))
        fs.stat_whitewater_invalid_types = int(np.count_nonzero(
            (values < 0) | (values > 2)))
    fs.stat_voxels = 0
    fs.stat_liquid_voxels = 0
    fs.stat_step_ms = 0.0
    fs.stat_substeps = 0
    fs.stat_cfl_clamped = False
    fs.stat_capillary_dt = 0.0
    fs.stat_capillary_substeps_required = 1
    fs.stat_capillary_clamped = False
    fs.stat_substep_limiter = "CACHE_PLAYBACK"
    fs.stat_surface_tension_active_voxels = 0
    fs.stat_surface_tension_max_curvature = 0.0
    fs.stat_surface_tension_max_acceleration = 0.0
    fs.stat_surface_tension_temporary_bytes = 0
    fs.stat_surface_tension_submission_ms = 0.0
    fs.stat_surface_tension_status = "CACHE_PLAYBACK"
    fs.stat_surface_tension_message = ""
    fs.stat_native_solver_message = ""
    fs.stat_learned_guess_message = ""
    fs.status = f"Cache frame {frame}: {fs.stat_particles:,} particles"
    warning = str(getattr(publication, "warning", "") or "")
    if warning:
        sess.set_error(scene, warning)
        fs.status = f"{fs.status} — {warning}"
    else:
        sess.clear_error(scene)
    _CACHE_OUTPUT_SETTINGS[scene_identity(scene)] = _cache_output_settings(scene, frame=frame)
    return frame_data


def ensure_session_before_frames(scene, reason):
    """Admit the solver before playback/render frame evaluation when needed."""
    fs = getattr(scene, "fluidsim", None) if scene is not None else None
    if fs is None or not getattr(fs, "live", False):
        return
    if getattr(fs, "cache_playback_enabled", False):
        return
    bridge = _bridge()
    sess = bridge.session()
    if sess.owns_scene(scene):
        return
    from . import production_bake

    if production_bake.any_bake_active():
        fs.status = _BAKE_ELSEWHERE_MESSAGE
        return
    try:
        from ..runtime.warp_runtime import (
            is_kernels_prewarmed,
            prewarm_simulation_kernels,
        )

        if not is_kernels_prewarmed():
            fs.status = "Compiling simulation kernels..."
        prewarm_simulation_kernels()
        sess.initialize(scene)
    except Exception as exc:  # noqa: BLE001 - never break playback or render
        sess.set_error(scene, repr(exc))
        fs.status = f"Solver initialization error: {exc}"
        print(f"FluidSim {reason} initialization failed: {exc!r}")


def handle_frame_change(sess, scene, depsgraph):
    """Interpret one Blender timeline event using the frozen preview policy."""
    fs = getattr(scene, "fluidsim", None)
    if fs is None or not fs.live:
        return
    frame = scene.frame_current
    if getattr(fs, "cache_playback_enabled", False):
        scene_id = scene_identity(scene)
        try:
            if (_CACHE_CURSORS.get(scene_id) == frame
                    and _CACHE_OUTPUT_SETTINGS.get(scene_id) == _cache_output_settings(scene)):
                return
            play_cache_frame(sess, scene, frame)
            # Do not consume a timeline frame until publication succeeds. A
            # repaired/replaced cache can then be retried at the same frame.
            _CACHE_CURSORS[scene_id] = frame
        except Exception as exc:  # noqa: BLE001 - never break playback
            sess.set_error(scene, repr(exc))
            fs.status = f"Cache playback error: {exc}"
            print(f"fluidSim cache playback failed: {exc!r}")
        return
    from . import production_bake

    if production_bake.any_bake_active():
        # The baking scene has Live off, so this is another scene: stepping,
        # resetting or re-admitting here would move the bake's solver.
        fs.status = _BAKE_ELSEWHERE_MESSAGE
        return
    if frame == sess.last_frame:
        return
    if not sess.owns_scene(scene):
        try:
            sess.initialize(scene, depsgraph=depsgraph)
        except Exception as exc:  # noqa: BLE001 - never break playback
            sess.set_error(scene, repr(exc))
            fs.status = f"Solver initialization error: {exc}"
            print(f"FluidSim playback initialization failed: {exc!r}")
            return

    bridge = _bridge()
    if frame <= sess.start_frame or frame < sess.last_frame:
        try:
            from . import pending_settings

            if not pending_settings.apply_pending_on_rewind(
                    scene, sess, depsgraph=depsgraph):
                sess.reset(scene, depsgraph=depsgraph)
        except Exception as exc:  # noqa: BLE001 - retain pending on failure
            sess.set_error(scene, repr(exc))
            fs.live = False
            fs.status = f"Pending settings apply failed; playback stopped: {exc}"
        sess.last_frame = frame
        return

    gap = (frame - sess.last_frame
           if sess.last_frame >= sess.start_frame else 1)
    bound = max(1, int(getattr(fs, "max_frame_catchup", 8)))
    if gap > bound:
        sess.last_frame = frame
        message = (
            f"Timeline jumped {gap} frames, past the {bound}-frame recovery "
            f"limit. The solver would be out of sync with the timeline. "
            f"Rewind to restart, or increase Maximum Playback Recovery "
            f"Frames under Advanced Playback.")
        sess.set_error(scene, message)
        fs.status = f"Solver desync: {message}"
        return

    # The timeline frame the solver state represents: catch-up frames that
    # stepped before a failure stay stepped, so a refused frame must not roll
    # the bookkeeping back past them (a retry would step them twice).
    advanced_to = sess.last_frame
    sess.last_frame = frame
    try:
        for offset in range(gap - 1, -1, -1):
            sess.sync_scene(scene, depsgraph)
            bridge.step_frame(
                scene, sess, refresh_pending=False,
                timeline_frame=frame - offset,
                publish_outputs=(offset == 0))
            advanced_to = frame - offset
    except Exception as exc:  # noqa: BLE001 - never break playback
        from ..sim.fields import TopologyCapacityError

        if isinstance(exc, TopologyCapacityError):
            sess.last_frame = advanced_to
            sess.set_error(scene, repr(exc))
            fs.live = False
            note = str(getattr(exc, "growth_note", "") or "")
            fs.status = (
                "Topology capacity blocked; Live paused, solver preserved "
                f"(need {int(exc.required):,}, capacity {int(exc.capacity):,})"
                + (f" — automatic growth: {note}" if note else ""))
            print(f"fluidSim topology step blocked: {exc!r}")
            return
        sess.set_error(scene, repr(exc))
        fs.live = False
        fs.status = f"Solver error: {exc}"
        from .output_publication import invalidate_deferred_outputs

        try:
            invalidate_deferred_outputs(scene)
        except Exception as output_error:  # noqa: BLE001 - always release the failed solver
            print(f"FluidSim deferred output invalidation failed: {output_error!r}")
        finally:
            sess.force_release(scene=scene, preserve_error=True)
        print(f"fluidSim step failed: {exc!r}")


def note_render_solver_frame(scene):
    """Remember which frame the solver is on when a render job starts.

    Playback during the job may advance that frame. The bookkeeping restore
    after the job is a desync only when the solver actually moved and does not
    land on the restored timeline frame. A paused simulation whose playhead is
    elsewhere must keep its state through a still render.
    """
    global _RENDER_SOLVER_FRAME
    sess = _bridge().session()
    if scene is not None and sess.owns_scene(scene):
        _RENDER_SOLVER_FRAME = sess.last_frame
    else:
        _RENDER_SOLVER_FRAME = None


def arm_render_frame_restore(frame):
    """Ignore exactly one Blender bookkeeping restore after a render job."""
    global _RENDER_RESTORE_FRAME, _ARMED_SOLVER_FRAME, _RENDER_SOLVER_FRAME
    _RENDER_RESTORE_FRAME = int(frame)
    _ARMED_SOLVER_FRAME = _RENDER_SOLVER_FRAME
    _RENDER_SOLVER_FRAME = None


@persistent
def _on_playback_pre(scene, *_args):
    try:
        arm_timeline_playback(scene)
    except Exception as exc:  # noqa: BLE001 - never break playback
        print(f"FluidSim playback arm failed: {exc!r}")


def catch_up_deferred_outputs(scene):
    """Publish outputs held back during playback (hidden, render-only)."""
    from . import output_publication
    if scene is None or not output_publication.has_deferred_outputs(scene):
        return
    try:
        output_publication.catch_up_deferred_outputs(scene, _bridge().session())
    except Exception as exc:  # noqa: BLE001 - never break playback/render/save
        print(f"FluidSim deferred output catch-up failed: {exc!r}")


@persistent
def _on_playback_post(scene, *_args):
    catch_up_deferred_outputs(scene)


@persistent
def _on_frame_change(scene, depsgraph):
    global _IN_FRAME_HANDLER
    global _RENDER_RESTORE_FRAME, _ARMED_SOLVER_FRAME
    restore_frame, _RENDER_RESTORE_FRAME = _RENDER_RESTORE_FRAME, None
    solver_frame_at_start = None
    if restore_frame is not None:
        solver_frame_at_start, _ARMED_SOLVER_FRAME = _ARMED_SOLVER_FRAME, None
    if (restore_frame is not None and scene is not None
            and scene.frame_current == restore_frame):
        if getattr(getattr(scene, "fluidsim", None),
                   "cache_playback_enabled", False):
            # The outputs still hold the last rendered frame. Publishing a
            # cached frame steps nothing, so republish the restored frame
            # instead of marking it as already shown.
            _CACHE_CURSORS.pop(scene_identity(scene), None)
        else:
            sess = _bridge().session()
            from . import production_bake
            # Releasing is only for a solver the render itself moved off the
            # playhead. A paused sim whose timeline was already elsewhere
            # still owns that state; wiping it on F12 loses the run.
            solver_moved = (
                solver_frame_at_start is None
                or sess.last_frame != solver_frame_at_start)
            if (sess.owns_scene(scene) and sess.last_frame != restore_frame
                    and solver_moved and not production_bake.any_bake_active()):
                fs = scene.fluidsim
                fs.live = False
                message = (
                    "Render ended at a different simulation frame. Live paused; "
                    "restart the simulation before resuming playback.")
                sess.set_error(scene, message)
                sess.force_release(scene=scene, preserve_error=True)
                fs.status = message
            return
    if _IN_FRAME_HANDLER or _SUPPRESS_FRAME_HANDLERS:
        return
    _IN_FRAME_HANDLER = True
    try:
        handle_frame_change(_bridge().session(), scene, depsgraph)
    finally:
        _IN_FRAME_HANDLER = False


def register_handlers():
    from ..unregister_guard import handler_registration

    handlers = bpy.app.handlers
    with handler_registration((
        (getattr(handlers, "frame_change_post", None), _on_frame_change),
        (getattr(handlers, "animation_playback_pre", None), _on_playback_pre),
        (getattr(handlers, "animation_playback_post", None), _on_playback_post),
    )):
        pass


def _remove_handlers():
    for name in ("frame_change_post", "animation_playback_pre",
                 "animation_playback_post"):
        handlers = getattr(bpy.app.handlers, name, None)
        if handlers is None:
            continue
        for fn in list(handlers):
            if getattr(fn, "__module__", "") == __name__:
                handlers.remove(fn)


def unregister_handlers():
    """Remove playback handlers before releasing their Solver Session."""
    from .output_publication import clear_deferred_outputs

    _remove_handlers()
    clear_cache_cursors()
    clear_deferred_outputs()
    _bridge().session().force_release()
