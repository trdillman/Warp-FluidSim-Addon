"""Pending Settings lifecycle policy and Blender interaction state.

Owns transition classification, applied snapshots/signatures, per-scene pending
state, live/reset/output application, debounce, revert/apply transitions, and
persistent depsgraph/undo/load handlers. UI, properties, playback, and the Solver
Session are adapters to this module.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

import bpy

from ..presets.schema import SCENE_OWNED_SETTINGS
from .scene_access import (
    active_domain_object,
    active_domain_settings,
    scene_get,
    scene_identity,
    scene_set,
)
from .solver_settings import (
    DIRECT_SETTING_FIELDS as _DIRECT_SETTING_FIELDS,
    SETTING_ALIASES as _SETTING_ALIASES,
    apply_gravity as _project_gravity,
    apply_scene_settings as _apply_scene_settings,
    domain_bounds as _domain_bounds,
    enum_setting_fields as _enum_setting_fields,
    normalize_domain_boundary_settings as _normalize_domain_boundary_settings,
    scene_quality_fidelity as _scene_quality_fidelity,
    validate_setting_registry as _validate_solver_setting_registry,
)

if TYPE_CHECKING:
    from .scene_bridge import Session

_handlers = getattr(getattr(bpy, "app", None), "handlers", None)
persistent = getattr(_handlers, "persistent", lambda fn: fn)


def session():
    from .scene_bridge import session as solver_session
    return solver_session()


class SceneUpdate(str, Enum):
    """Kinds of scene edits that can affect an active solver session."""

    REBUILD = "REBUILD"
    RESET = "RESET"
    LIVE = "LIVE"
    SYNC = "SYNC"
    OUTPUT = "OUTPUT"
    SURFACE = "SURFACE"
    WHITEWATER = "WHITEWATER"


class SettingTier(str, Enum):
    """Exhaustive lifecycle classification for scene FluidSim properties."""

    LIVE = "LIVE"
    SYNC = "SYNC"
    OUTPUT = "OUTPUT"
    SURFACE = "SURFACE"
    WHITEWATER = "WHITEWATER"
    RESET = "RESET"
    REINITIALIZE = "REINITIALIZE"
    AUTHORED_NEXT_RUN = "AUTHORED_NEXT_RUN"
    ADAPTER = "ADAPTER"
    PRESENTATION = "PRESENTATION"


_LIVE_REGISTRY_FIELDS = frozenset({
    "time_scale", "cfl", "min_substeps", "max_substeps", "gravity",
    "use_scene_gravity", "sample_type", "flip_ratio",
    "trace_mode", "relax_enabled", "relax_strength", "relax_mode",
    "max_speed", "limit_behavior", "limit_percent", "directional_force",
    "omnidirectional_force_center", "omnidirectional_force_strength",
    "omnidirectional_force_radius", "force_diffusion", "dissipation_enabled",
    "dissipation_attribute", "dissipation_rate", "dissipation_target",
    "attraction_enabled", "attraction_strength", "attraction_max_distance",
    "count_stiffness", "pressure_solver",
    "pressure_iterations", "pressure_tolerance", "pressure_threshold",
    "pressure_preconditioner",
    "viscosity_enabled", "viscosity_solver", "viscosity_constant",
    "viscosity_from_particles", "viscosity_iterations",
    "viscosity_tolerance", "surface_tension_coefficient",
    "surface_tension_density", "surface_tension_band_voxels",
    "surface_tension_safety", "surface_tension_smoothing_iterations",
    "species_mixing_rate",
    "ww_churn_decay", "ww_churn_gain",
    "ww_churn_threshold", "ww_emission_rate", "ww_min_speed",
    "ww_life_min", "ww_life_max", "ww_bubble_drag", "ww_spray_drag",
    "ww_surface_band", "ww_foam_band", "ww_spray_min_speed",
    "ww_type_hysteresis", "ww_foam_advection", "ww_foam_preservation",
    "ww_foam_density_influence", "ww_foam_life_multiplier",
    "ww_bubble_buoyancy", "ww_bubble_life_multiplier",
    "ww_spray_gravity_scale", "ww_spray_life_multiplier",
    "auto_grow_particles", "particle_growth_failure_policy",
})
_OUTPUT_REGISTRY_FIELDS = frozenset({
    "liquid_view_mode", "show_surface", "show_particles", "show_whitewater",
    "view_surface", "view_particles", "view_surface_overridden", "view_particles_overridden",
    "particle_display_fraction", "particle_display_scale", "gpu_particle_preview",
    "surface_attribute_mode", "particle_attribute_mode",
    "whitewater_attribute_mode", "whitewater_display_scale",
    "whitewater_display_fraction",
    "whitewater_output_mode",
    "surface_material", "particle_material", "whitewater_material",
    "foam_material", "bubble_material", "spray_material",
    "output_collection_name", "show_overlay",
    "liquid_display_mode", "liquid_preview_enabled", "liquid_preview_scale",
    "liquid_preview_radius_multiplier", "liquid_preview_absorption",
    "liquid_preview_whitewater",
})
_SURFACE_REGISTRY_FIELDS = frozenset({
    "surface_enabled", "particle_radius_scale",
    "surface_splat_radius", "surface_resolution_mode",
    "surface_resolution_multiplier", "surface_voxel_size",
    "surface_leaf_capacity_scale", "surface_max_dense_dim",
    "surface_update_cadence", "live_surface_publish_cadence",
    "surface_build_lowres_sdf", "surface_filter_type",
    "surface_filter_iterations", "surface_filter_strength",
    "surface_dilate_iterations", "surface_dilate_strength",
    "surface_erode_iterations", "surface_erode_strength",
    "surface_smooth_type", "surface_smooth_iterations",
    "surface_smooth_strength",
    "surface_detail_enabled", "surface_detail_neighbor_radius",
    "surface_detail_max_stretch", "surface_detail_flatten",
    "surface_smooth_preserve_splashes",
    "surface_waves_enabled", "surface_waves_detail",
    "surface_waves_strength", "surface_waves_damping",
    "surface_sheet_detail_enabled", "surface_sheet_detail_split",
    "surface_sheet_detail_thin", "surface_sheet_detail_max_age",
})
_RESET_REGISTRY_FIELDS = frozenset({
    "particles_per_voxel", "topology_expand", "open_boundaries", "domain_sdf_walls",
    "surface_tension_enabled", "species_enabled",
    "narrow_band_enabled", "narrow_band_voxels",
    "pressure_learned_guess",
    "height_enabled", "height_base", "height_back_mode", "height_profile_image",
    "height_profile_scale", "height_emission_mode", "height_velocity",
    "height_emit_particles",
    "export_attributes",
    "surface_attribute_velocity", "surface_attribute_speed", "surface_attribute_vorticity", "surface_attribute_age", "surface_attribute_lifetime", "surface_attribute_color", "surface_attribute_source_id", "surface_attribute_viscosity", "surface_attribute_density", "surface_attribute_motion", "particles_attribute_velocity", "particles_attribute_speed", "particles_attribute_vorticity", "particles_attribute_age", "particles_attribute_lifetime", "particles_attribute_color", "particles_attribute_source_id", "particles_attribute_uid", "particles_attribute_viscosity", "particles_attribute_density", "whitewater_attribute_velocity", "whitewater_attribute_speed", "whitewater_attribute_age", "whitewater_attribute_lifetime", "whitewater_attribute_type",
})
_REINITIALIZE_REGISTRY_FIELDS = frozenset({
    "domain_object", "voxel_size", "resolution_divisions", "leaf_capacity",
    "max_particles", "max_whitewater",
    "profiling_enabled", "profiling_sync",
    # The scene-level Quality tier rescales solver knobs (voxel size, substeps,
    # iterations, particles), so a change re-derives grid allocation: rebuild.
    "quality",
})
_AUTHORED_NEXT_RUN_FIELDS = frozenset({
    "report_path", "benchmark_frames",
    "benchmark_baseline", "cache_enabled",
    "cache_path", "cache_compress",
    "cache_use_custom_range", "cache_frame_start", "cache_frame_end",
    "active_preset_id", "product_preset", "setup_mode",
    "bake_start", "bake_end", "cache_format", "checkpoint_interval",
})
_ADAPTER_FIELDS = frozenset({
    "live", "cache_playback_enabled", "max_frame_catchup",
})
_PRESENTATION_FIELDS = frozenset({
    "ui_mode", "deck_shown", "deck_stage",
    "capacity_show_alternatives", "height_error", "status", "stat_particles",
    "stat_voxels", "stat_liquid_voxels", "stat_whitewater", "stat_step_ms",
    "stat_substeps",
    "stat_cfl_clamped", "stat_whitewater_admitted",
    "stat_whitewater_dropped", "stat_whitewater_policy",
    "stat_whitewater_required", "stat_whitewater_status",
    "stat_whitewater_foam", "stat_whitewater_bubbles",
    "stat_whitewater_spray", "stat_whitewater_invalid_types",
    "stat_capillary_dt", "stat_capillary_substeps_required",
    "stat_capillary_clamped", "stat_substep_limiter",
    "stat_surface_tension_active_voxels",
    "stat_surface_tension_max_curvature",
    "stat_surface_tension_max_acceleration",
    "stat_surface_tension_temporary_bytes",
    "stat_surface_tension_submission_ms", "stat_surface_tension_status",
    "stat_surface_tension_message", "stat_native_solver_message",
    "stat_learned_guess_message",
    "bake_status", "bake_progress",
    "bake_message",
})

_TIER_FIELDS = {
    SettingTier.LIVE: _LIVE_REGISTRY_FIELDS,
    SettingTier.OUTPUT: _OUTPUT_REGISTRY_FIELDS,
    SettingTier.SURFACE: _SURFACE_REGISTRY_FIELDS,
    SettingTier.WHITEWATER: frozenset({"whitewater_enabled"}),
    SettingTier.RESET: _RESET_REGISTRY_FIELDS,
    SettingTier.REINITIALIZE: _REINITIALIZE_REGISTRY_FIELDS,
    SettingTier.AUTHORED_NEXT_RUN: _AUTHORED_NEXT_RUN_FIELDS,
    SettingTier.ADAPTER: _ADAPTER_FIELDS,
    SettingTier.PRESENTATION: _PRESENTATION_FIELDS,
    SettingTier.SYNC: frozenset(),
}
SETTING_TRANSITION_REGISTRY = {
    name: tier for tier, names in _TIER_FIELDS.items() for name in names
}

# Which group holds a setting is not a lifecycle question, so the tier above
# does not answer it. The class that declares a field owns it:
# ``FLUIDSIM_PG_scene`` (``Scene.fluidsim``) declares ``SCENE_OWNED_SETTINGS`` and
# ``FLUIDSIM_PG_domain`` (the designated domain object's ``fluidsim_domain``)
# declares every other setting, never both. A write or read through the other
# group raises instead of landing on a ghost.


def _declaring_group(scene_fs, domain_fs, name):
    """The already-resolved group that declares ``name``.

    Pending detection, applied-state capture and revert read through this so a
    signature samples the datablock the user's edit actually landed on. It takes
    the two groups resolved once, rather than once per field.
    """
    return scene_fs if name in SCENE_OWNED_SETTINGS else domain_fs


def declaring_group(scene, name):
    """The settings group that declares ``name``: where its value lives.

    ``scene.fluidsim`` for a scene-owned setting, otherwise the designated
    domain object's ``fluidsim_domain`` (``None`` without one). Code that holds
    a value produced outside a panel, such as the preset operators in
    ``operator_domains/presets.py``, resolves the destination through this
    function and not through a copy of the partition.
    """
    return _declaring_group(*_signature_owners(scene), name)


def validate_transition_registry(declared_fields=None):
    """Fail closed on overlap, omission, or undeclared lifecycle policy."""
    seen = set()
    overlap = set()
    for names in _TIER_FIELDS.values():
        overlap.update(seen & set(names))
        seen.update(names)
    if overlap:
        raise ValueError("Conflicting Pending Settings tiers: "
                         + ", ".join(sorted(overlap)))
    if declared_fields is not None:
        declared = set(declared_fields)
        missing = declared - seen
        unknown = seen - declared
        if missing or unknown:
            raise ValueError(
                f"Pending Settings registry mismatch; missing={sorted(missing)}, "
                f"unknown={sorted(unknown)}")
    _validate_solver_setting_registry()
    return True


_SCENE_UPDATE_REASONS = {
    SceneUpdate.REBUILD: "Solver allocation changed",
    SceneUpdate.RESET: "Simulation settings changed",
    SceneUpdate.LIVE: "Live setting stored; applies on initialization",
    SceneUpdate.SYNC: "Scene source settings changed",
    SceneUpdate.OUTPUT: "Viewport display settings changed",
    SceneUpdate.SURFACE: "Surface display settings changed",
    SceneUpdate.WHITEWATER: "Whitewater display settings changed",
}


_HOT_SETTING_FIELDS = frozenset({
    "time_scale", "cfl", "min_substeps", "max_substeps",
    "sample_type", "flip_ratio", "trace_mode", "relax_enabled",
    "relax_strength", "relax_mode", "max_speed", "limit_behavior",
    "limit_percent", "directional_force", "omnidirectional_force_center",
    "omnidirectional_force_strength", "omnidirectional_force_radius",
    "force_diffusion", "dissipation_enabled", "dissipation_attribute",
    "dissipation_rate", "dissipation_target", "attraction_enabled",
    "attraction_strength", "attraction_max_distance", "count_stiffness",
    "pressure_solver", "pressure_iterations", "pressure_tolerance",
    "pressure_threshold", "pressure_preconditioner",
    "viscosity_enabled", "viscosity_solver",
    "viscosity_constant", "viscosity_from_particles",
    "viscosity_iterations", "viscosity_tolerance",
    "surface_tension_coefficient", "surface_tension_density",
    "surface_tension_band_voxels", "surface_tension_safety",
    "surface_tension_smoothing_iterations", "species_mixing_rate",
    "ww_churn_decay", "ww_churn_gain", "ww_churn_threshold",
    "ww_emission_rate", "ww_min_speed", "ww_life_min", "ww_life_max",
    "ww_bubble_drag", "ww_spray_drag", "ww_surface_band", "ww_foam_band",
    "ww_spray_min_speed", "ww_type_hysteresis", "ww_foam_advection",
    "ww_foam_preservation", "ww_foam_density_influence",
    "ww_foam_life_multiplier", "ww_bubble_buoyancy",
    "ww_bubble_life_multiplier", "ww_spray_gravity_scale",
    "ww_spray_life_multiplier",
})

_LIVE_REFRESH_SETTING_FIELDS = frozenset()
_LIVE_SETTING_FIELDS = _HOT_SETTING_FIELDS | _LIVE_REFRESH_SETTING_FIELDS

_RESET_SETTING_FIELDS = frozenset({
    "particles_per_voxel", "topology_expand", "open_boundaries", "domain_sdf_walls",
    "surface_tension_enabled", "species_enabled",
    "narrow_band_enabled", "narrow_band_voxels",
    "pressure_learned_guess",
    "export_attributes",
    "surface_attribute_velocity", "surface_attribute_speed", "surface_attribute_vorticity", "surface_attribute_age", "surface_attribute_lifetime", "surface_attribute_color", "surface_attribute_source_id", "surface_attribute_viscosity", "surface_attribute_density", "surface_attribute_motion", "particles_attribute_velocity", "particles_attribute_speed", "particles_attribute_vorticity", "particles_attribute_age", "particles_attribute_lifetime", "particles_attribute_color", "particles_attribute_source_id", "particles_attribute_uid", "particles_attribute_viscosity", "particles_attribute_density", "whitewater_attribute_velocity", "whitewater_attribute_speed", "whitewater_attribute_age", "whitewater_attribute_lifetime", "whitewater_attribute_type",
})

_SURFACE_SETTING_FIELDS = frozenset({
    "surface_enabled", "particle_radius_scale", "surface_splat_radius",
    "surface_resolution_mode", "surface_resolution_multiplier",
    "surface_voxel_size", "surface_leaf_capacity_scale",
    "surface_max_dense_dim", "surface_update_cadence",
    "live_surface_publish_cadence",
    "surface_build_lowres_sdf", "surface_filter_type",
    "surface_filter_iterations", "surface_filter_strength",
    "surface_dilate_iterations", "surface_dilate_strength",
    "surface_erode_iterations", "surface_erode_strength",
    "surface_smooth_type", "surface_smooth_iterations",
    "surface_smooth_strength",
    "surface_detail_enabled", "surface_detail_neighbor_radius",
    "surface_detail_max_stretch", "surface_detail_flatten",
    "surface_smooth_preserve_splashes",
    "surface_waves_enabled", "surface_waves_detail",
    "surface_waves_strength", "surface_waves_damping",
    "surface_sheet_detail_enabled", "surface_sheet_detail_split",
    "surface_sheet_detail_thin", "surface_sheet_detail_max_age",
})


_REINIT_SETTING_FIELDS = frozenset({
    "domain_object", "voxel_size", "resolution_divisions", "leaf_capacity",
    "max_particles", "max_whitewater", "profiling_enabled", "profiling_sync",
    # Scene-level Quality tier, authored and read on scene.fluidsim, so editing
    # it flags a pending rebuild.
    "quality",
})
_RESET_SCENE_FIELDS = _RESET_SETTING_FIELDS | frozenset({
    "height_enabled", "height_base", "height_back_mode",
    "height_profile_image", "height_profile_scale", "height_emission_mode",
    "height_velocity", "height_emit_particles",
})
_RESET_OBJECT_FIELDS = frozenset({
    "role", "point_source_representation", "mesh_evaluation_mode",
    "emission_mode", "auto_inject_seed",
    "emit_rate", "source_sampling_mode", "source_sampling_multiplier",
    # Two-way rigid coupling: a Dynamic body restarts from its authored state.
    "collider_dynamic", "collider_static", "collider_initial_velocity",
    # Height Fill keeps out of a collider unless this override is on.
    "allow_height_fill",
})

def _signature_owners(scene):
    """Return ``(scene_fs, domain_fs)`` — the two datablocks signature fields
    resolve to. ``domain_fs`` is ``active_domain_settings``: the designated
    domain object's ``fluidsim_domain``, or ``None`` without one."""
    return getattr(scene, "fluidsim", None), active_domain_settings(scene)


@dataclass
class SceneInteractionState:
    """Per-scene applied snapshots and cached pending presentation."""

    scene: object
    applied_reset_signature: tuple | None = None
    applied_reinit_signature: tuple | None = None
    current_reset_signature: tuple | None = None
    current_reinit_signature: tuple | None = None
    reset_snapshot: dict = field(default_factory=dict)
    object_reset_snapshot: tuple = ()
    reinit_snapshot: dict = field(default_factory=dict)
    domain_matrix_snapshot: object = None
    # Quality model stamp (blender.quality_tiers) of the applied run: Revert puts
    # it back so an old file does not lose its legacy Quality multiplier.
    quality_model_snapshot: object = None
    # Values a Quality tier overwrote since the applied run, keyed by
    # (domain, name): [domain object, name, value before, value written].
    tier_writes: dict = field(default_factory=dict)
    applied_device: str = ""
    pending_action: SceneUpdate | None = None
    pending_reasons: tuple = ()
    blocked_reason: str = ""
    suppress_callbacks: bool = False
    timer_scheduled: bool = False
    capacity_plan_timer_scheduled: bool = False


_INTERACTION_STATES = {}


def _interaction_state(scene):
    key = scene_identity(scene)
    state = _INTERACTION_STATES.get(key)
    if state is None or state.scene is not scene:
        state = SceneInteractionState(scene=scene)
        _INTERACTION_STATES[key] = state
    return state


def callbacks_suppressed(scene) -> bool:
    """True while an owner (setup rollback, pending revert) restores values."""
    key = scene_identity(scene)
    state = _INTERACTION_STATES.get(key)
    return bool(state is not None and state.scene is scene and state.suppress_callbacks)


@contextmanager
def suppress_callbacks(scene):
    """Temporarily suppress setting callbacks, preserving nested owner state."""
    state = _interaction_state(scene)
    previous = state.suppress_callbacks
    state.suppress_callbacks = True
    try:
        yield
    finally:
        state.suppress_callbacks = previous


def _stable_value(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    pointer = getattr(value, "as_pointer", None)
    if callable(pointer):
        try:
            return ("ID", int(pointer()))
        except (TypeError, ValueError, ReferenceError):
            pass
    name = getattr(value, "name", None)
    if isinstance(name, str):
        return ("ID", name, id(value))
    try:
        return tuple(_stable_value(item) for item in value)
    except TypeError:
        return repr(value)


def _snapshot_value(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if callable(getattr(value, "as_pointer", None)):
        return value
    try:
        return tuple(value)
    except TypeError:
        return value


def _configured_device():
    from ..preferences import configured_device

    return str(configured_device())


def _read_setting(owner, name):
    """Read ``name`` straight off its owning settings group.

    ``None`` only when there is no group to read from (a scene with no domain
    object designated). A group that is present but does not declare the field
    raises ``AttributeError``: that is a wrong-group read, and a default here
    would hide it (defects #1, #3, #5).
    """
    return None if owner is None else getattr(owner, name)


def _participates(pg):
    """Whether an object's FluidSim group feeds the simulation.

    Every Blender object carries the group, so cameras, lights, the domain and
    FluidSim's own output objects all have one at role ``NONE``. Only a tagged
    role or an auto-injected seed enters the reset signature: adding or
    deleting a bystander is not a simulation change. A role change still is,
    since it moves the object into or out of this set.
    """
    return pg.role != "NONE" or bool(pg.auto_inject_seed)


def _reset_signature(scene):
    scene_fs, domain_fs = _signature_owners(scene)
    values = [(name, _stable_value(_read_setting(_declaring_group(scene_fs, domain_fs, name), name)))
              for name in sorted(_RESET_SCENE_FIELDS)]
    objects = []
    for obj in getattr(scene, "objects", ()) or ():
        pg = getattr(obj, "fluidsim", None)
        if pg is None or not _participates(pg):
            continue
        object_id = _stable_value(obj)
        fields = tuple((name, _stable_value(getattr(pg, name)))
                       for name in sorted(_RESET_OBJECT_FIELDS))
        objects.append((object_id, fields))
    values.append(("objects", tuple(sorted(objects, key=repr))))
    return tuple(values)


def _reinit_signature(scene):
    scene_fs, domain_fs = _signature_owners(scene)
    values = [(name, _stable_value(_read_setting(_declaring_group(scene_fs, domain_fs, name), name)))
              for name in sorted(_REINIT_SETTING_FIELDS)]
    # domain_object is the scene-level identity pointer (excluded from migration),
    # so it is always read from scene.fluidsim.
    domain = active_domain_object(scene)
    values.append(("domain_identity", _stable_value(domain)))
    try:
        values.append(("domain_bounds", _stable_value(_domain_bounds(scene))))
    except Exception as exc:  # preserve a deterministic, visible pending reason
        values.append(("domain_bounds_error", repr(exc)))
    values.append(("device", _configured_device()))
    # Legacy scenes scale the stored values by the hidden Quality multiplier;
    # switching to real tier values changes the grid even when no value moves.
    try:
        from .quality_tiers import is_explicit

        values.append(("quality_model", bool(is_explicit(scene))))
    except Exception as exc:  # noqa: BLE001 - keep a deterministic signature
        values.append(("quality_model_error", repr(exc)))
    return tuple(values)


def current_interaction_signatures(scene):
    """Return canonical reset/reinitialize signatures for undo/script checks."""
    return _reset_signature(scene), _reinit_signature(scene)


def _signature_changes(applied, current):
    if applied is None:
        # A missing snapshot is unknown, not proof that the values match.
        return tuple(sorted(name for name, _value in current))
    old = dict(applied)
    new = dict(current)
    return tuple(sorted(name for name in set(old) | set(new)
                        if old.get(name) != new.get(name)))


def _pending_label(action):
    if action is SceneUpdate.REBUILD:
        return "REINIT_PENDING"
    if action is SceneUpdate.RESET:
        return "RESET_PENDING"
    return "NONE"


_PENDING_ACTION_PRESENTATION = {
    "NONE": {
        "summary_template": "",
        "reason_detail": "",
        "action_label": "",
        "action_operator": "",
    },
    "RESET_PENDING": {
        "summary_template": "{count} change(s) staged for reset",
        "reason_detail": "will apply after reset",
        "action_label": "Reset Now",
        "action_operator": "fluidsim.apply_pending_reset",
    },
    "REINIT_PENDING": {
        "summary_template": "{count} change(s) staged to reinitialize the solver",
        "reason_detail": "will apply when the solver is reinitialized",
        "action_label": "Reinitialize Now",
        "action_operator": "fluidsim.apply_pending_reinitialize",
    },
}


def _action_presentation(action, count):
    presentation = _PENDING_ACTION_PRESENTATION.get(
        action, _PENDING_ACTION_PRESENTATION["NONE"])
    return {
        "summary": presentation["summary_template"].format(count=count),
        "reason_detail": presentation["reason_detail"],
        "action_label": presentation["action_label"],
        "action_operator": presentation["action_operator"],
    }


def _new_presentation_epoch():
    import secrets

    return secrets.token_hex(8)


# Tags the cached pending properties with the session that wrote them. The
# properties are scene custom properties, so they are saved into the .blend;
# a new epoch on every file load (and per process) keeps a saved "pending"
# badge from describing a solver session that no longer exists.
_presentation_epoch = _new_presentation_epoch()


def _cache_pending_presentation(scene, state):
    action = _pending_label(state.pending_action)
    scene_set(scene, "fluidsim_pending_action", action)
    scene_set(scene, "fluidsim_pending_count", len(state.pending_reasons))
    scene_set(scene, "fluidsim_pending_reasons", "\n".join(state.pending_reasons))
    scene_set(scene, "fluidsim_pending_blocked", state.blocked_reason)
    scene_set(scene, "fluidsim_pending_epoch", _presentation_epoch)


def pending_presentation(scene):
    """Return draw-safe cached pending data without inspecting RNA or geometry."""
    state = _INTERACTION_STATES.get(scene_identity(scene))
    if state is None:
        if str(scene_get(scene, "fluidsim_pending_epoch", "")) != _presentation_epoch:
            # Written by another session (a saved file): nothing is applied
            # in this one, so nothing can be pending against it.
            result = {"action": "NONE", "count": 0, "reasons": (),
                      "blocked_reason": ""}
            result.update(_action_presentation("NONE", 0))
            return result
        reasons = tuple(filter(None, str(scene_get(
            scene, "fluidsim_pending_reasons", "")).splitlines()))
        action = str(scene_get(scene, "fluidsim_pending_action", "NONE"))
        count = int(scene_get(scene, "fluidsim_pending_count", len(reasons)))
        result = {
            "action": action,
            "count": count,
            "reasons": reasons,
            "blocked_reason": str(scene_get(
                scene, "fluidsim_pending_blocked", "")),
        }
        result.update(_action_presentation(action, count))
        return result
    action = _pending_label(state.pending_action)
    count = len(state.pending_reasons)
    result = {
        "action": action,
        "count": count,
        "reasons": state.pending_reasons,
        "blocked_reason": state.blocked_reason,
    }
    result.update(_action_presentation(action, count))
    return result


def refresh_pending_state(scene, sess=None, *, use_cached=False):
    state = _interaction_state(scene)
    if state.applied_reset_signature is None:
        state.pending_action = None
        state.pending_reasons = ()
        state.blocked_reason = ""
        _cache_pending_presentation(scene, state)
        return state
    cached = (use_cached and state.current_reset_signature is not None
              and state.current_reinit_signature is not None)
    if cached:
        reset_now = state.current_reset_signature
        reinit_now = state.current_reinit_signature
    else:
        reset_now, reinit_now = current_interaction_signatures(scene)
        state.current_reset_signature = reset_now
        state.current_reinit_signature = reinit_now
    reinit_changes = _signature_changes(state.applied_reinit_signature, reinit_now)
    reset_changes = _signature_changes(state.applied_reset_signature, reset_now)
    if reinit_changes:
        state.pending_action = SceneUpdate.REBUILD
        state.pending_reasons = tuple(f"Reinitialize: {name}" for name in reinit_changes)
    elif reset_changes:
        state.pending_action = SceneUpdate.RESET
        state.pending_reasons = tuple(f"Reset: {name}" for name in reset_changes)
    else:
        state.pending_action = None
        state.pending_reasons = ()
        state.blocked_reason = ""
        if not cached:
            # Nothing waits to be applied, so tier values written since the
            # run are live already; a later Revert must not bring older ones
            # back. Only a fresh signature can say so.
            state.tier_writes.clear()
    _cache_pending_presentation(scene, state)
    return state


def _snapshot_object_reset_values(scene):
    result = []
    for obj in getattr(scene, "objects", ()) or ():
        pg = getattr(obj, "fluidsim", None)
        if pg is not None:
            result.append((obj, {name: _snapshot_value(getattr(pg, name))
                                 for name in _RESET_OBJECT_FIELDS}))
    return tuple(result)


def _read_quality_model(scene):
    from .quality_tiers import QUALITY_MODEL_KEY

    try:
        return scene.get(QUALITY_MODEL_KEY)
    except (AttributeError, TypeError):
        return None


def _restore_quality_model(scene, value) -> None:
    from .quality_tiers import QUALITY_MODEL_KEY

    try:
        if value is None:
            if QUALITY_MODEL_KEY in scene:
                del scene[QUALITY_MODEL_KEY]
        else:
            scene[QUALITY_MODEL_KEY] = value
    except (AttributeError, TypeError, KeyError):
        pass


def _object_key(obj):
    pointer = getattr(obj, "as_pointer", None)
    try:
        return pointer() if callable(pointer) else id(obj)
    except ReferenceError:
        return id(obj)


def note_tier_writes(scene, obj, writes, baseline_before, adopted_before=None) -> None:
    """Record what a Quality tier overwrote on ``obj``, oldest value first.

    ``writes`` maps a domain setting to ``(value before, value written)``.
    Nothing is kept before a run has been applied: there is nothing to revert to.
    """
    from .quality_tiers import ADOPTED_VALUES_KEY, TIER_BASELINE_KEY

    state = _interaction_state(scene)
    if state.applied_reset_signature is None:
        return
    key = _object_key(obj)
    for name, (before, written) in writes.items():
        entry = state.tier_writes.get((key, name))
        if entry is None:
            state.tier_writes[(key, name)] = [obj, name, _snapshot_value(before), written]
        else:
            entry[3] = written
    state.tier_writes.setdefault(
        (key, TIER_BASELINE_KEY), [obj, TIER_BASELINE_KEY, baseline_before, None])
    state.tier_writes.setdefault(
        (key, ADOPTED_VALUES_KEY), [obj, ADOPTED_VALUES_KEY, adopted_before, None])
    # Writes that left nothing pending were applied live: retire them now.
    refresh_pending_state(scene)


def _same_value(current, written) -> bool:
    if isinstance(written, float):
        try:
            return abs(float(current) - written) <= 1e-4 * max(1.0, abs(written))
        except (TypeError, ValueError):
            return False
    return current == written


def _restore_tier_writes(state, restored_domain=None) -> frozenset:
    """Put back the values a Quality tier wrote since the applied run.

    On ``restored_domain`` (the applied run's, which the snapshots already
    put back) only fields outside those snapshots are restored; other domains
    get every recorded value. ``voxel_size`` (derived) and values edited again
    since the tier wrote them are left alone. Returns the names put back.
    """
    restored_key = None if restored_domain is None else _object_key(restored_domain)
    from .quality_tiers import ADOPTED_VALUES_KEY, TIER_BASELINE_KEY

    restored = set()
    retained = {}
    forced = set()  # liquid floors: kept in the restored baseline as they are
    live_baselines = {}
    for obj, name, before, written in list(state.tier_writes.values()):
        try:
            if name in (TIER_BASELINE_KEY, ADOPTED_VALUES_KEY):
                if name == TIER_BASELINE_KEY:
                    live_baselines[_object_key(obj)] = obj.get(name)
                if before is None:
                    if obj.get(name) is not None:
                        del obj[name]
                else:
                    obj[name] = before
                continue
            if name == "voxel_size":
                continue
            if (_object_key(obj) == restored_key
                    and (name in state.reinit_snapshot or name in state.reset_snapshot)):
                continue
            group = getattr(obj, "fluidsim_domain", None)
            current = None if group is None else getattr(group, name)
            if group is None or not _same_value(current, written):
                # A later edit, such as a Liquid raising the substep floor,
                # stays; remember it so the restored baseline can keep it.
                if group is not None:
                    retained.setdefault(_object_key(obj), {})[name] = current
                continue
            setattr(group, name, before)
            restored.add(name)
            if name == "max_substeps":
                floored = _keep_liquid_substep_floor(group)
                if floored is not None:
                    retained.setdefault(_object_key(obj), {})[name] = floored
                    forced.add((_object_key(obj), name))
        except (ReferenceError, AttributeError, TypeError, KeyError):
            continue
    _reconcile_retained_baseline(state, retained, live_baselines, forced)
    state.tier_writes.clear()
    return frozenset(restored)


def _keep_liquid_substep_floor(group):
    """Raise a restored Max Substeps back to what a viscous or surface-tension
    liquid needs. A tier cap that already met the floor was journalled as a
    tier write only, so putting it back would drop below the floor. Returns
    the raised value, or None when the cap was fine."""
    from ..sim.quality_contract import SMALL_STEP_MAX_SUBSTEPS

    needs_small = bool(group.viscosity_enabled or group.surface_tension_enabled)
    if not needs_small or group.max_substeps >= SMALL_STEP_MAX_SUBSTEPS:
        return None
    group.max_substeps = SMALL_STEP_MAX_SUBSTEPS
    return group.max_substeps


def _reconcile_retained_baseline(state, retained, live_baselines, forced=frozenset()) -> None:
    """Keep a retained Liquid adjustment in the baseline Revert just restored.

    ``follow_liquid_substeps`` updates the baseline when it moves Max Substeps.
    Revert puts the applied baseline back, which would otherwise call that
    retained cap a hand edit.
    """
    import json

    from .quality_tiers import TIER_BASELINE_KEY

    if not retained:
        return
    seen = set()
    for obj, name, _before, _written in state.tier_writes.values():
        key = _object_key(obj)
        if key in seen or key not in retained:
            continue
        seen.add(key)
        live = live_baselines.get(key)
        try:
            restored_raw = obj.get(TIER_BASELINE_KEY)
            restored = json.loads(restored_raw) if restored_raw else None
            live_data = json.loads(live) if live else None
        except (AttributeError, TypeError, ValueError):
            continue
        if (not isinstance(restored, dict) or not isinstance(restored.get("settings"), dict)
                or not isinstance(live_data, dict)
                or not isinstance(live_data.get("settings"), dict)):
            continue
        changed = False
        for field, current in retained[key].items():
            live_value = live_data["settings"].get(field, current)
            if ((key, field) in forced or _same_value(live_value, current)) \
                    and field in restored["settings"]:
                restored["settings"][field] = current
                changed = True
        if not changed:
            continue
        try:
            obj[TIER_BASELINE_KEY] = json.dumps(restored, sort_keys=True)
        except (TypeError, AttributeError):
            continue


def capture_applied_state(scene, sess=None, *, reset_only=False):
    state = _interaction_state(scene)
    reset_signature, reinit_signature = current_interaction_signatures(scene)
    scene_fs, domain_fs = _signature_owners(scene)
    state.applied_reset_signature = reset_signature
    state.current_reset_signature = reset_signature
    state.current_reinit_signature = reinit_signature
    state.reset_snapshot = {
        name: _snapshot_value(_read_setting(_declaring_group(scene_fs, domain_fs, name), name))
        for name in _RESET_SCENE_FIELDS}
    state.object_reset_snapshot = _snapshot_object_reset_values(scene)
    # Any applied run (a reset too) accepts the tier writes made before it. A
    # reset is refused while a rebuild is pending, so none are left unapplied.
    state.tier_writes.clear()
    if not reset_only:
        state.applied_reinit_signature = reinit_signature
        state.reinit_snapshot = {
            name: _snapshot_value(_read_setting(_declaring_group(scene_fs, domain_fs, name), name))
            for name in _REINIT_SETTING_FIELDS
        }
        domain = active_domain_object(scene)
        matrix = getattr(domain, "matrix_world", None)
        state.domain_matrix_snapshot = (
            matrix.copy() if matrix is not None and hasattr(matrix, "copy") else matrix)
        state.quality_model_snapshot = _read_quality_model(scene)
        state.applied_device = _configured_device()
    state.pending_action = None
    state.pending_reasons = ()
    state.blocked_reason = ""
    _cache_pending_presentation(scene, state)
    if reset_only:
        return refresh_pending_state(scene, sess or session())
    return state


def _tag_view3d_redraw():
    screen = getattr(bpy.context, "screen", None)
    for area in getattr(screen, "areas", []) or []:
        if getattr(area, "type", "") == "VIEW_3D":
            area.tag_redraw()


def _apply_gravity(scene, settings):
    return _project_gravity(scene, settings)


def _setting_targets(fields):
    targets = {
        _SETTING_ALIASES.get(source, source)
        for source in _DIRECT_SETTING_FIELDS if source in fields
    }
    targets.update(
        _SETTING_ALIASES.get(target, target)
        for target, (source, _enum_type) in _enum_setting_fields().items()
        if source in fields
    )
    return targets


def _apply_realtime_solver_settings(scene, sess: Session | None = None):
    """Atomically push live settings into the running solver."""
    sess = sess or session()
    if not sess.owns_scene(scene):
        return False
    fs = active_domain_settings(scene)
    solver = sess.solver
    settings = getattr(solver, "settings", None)
    if settings is None:
        return False
    targets = _setting_targets(_LIVE_SETTING_FIELDS) | {"gravity"}
    previous = {
        target: getattr(settings, target)
        for target in targets if hasattr(settings, target)
    }
    try:
        _apply_scene_settings(fs, settings, _LIVE_SETTING_FIELDS,
                              quality_fidelity=_scene_quality_fidelity(scene))
        _apply_gravity(scene, settings)
        _refuse_narrow_band_conflicts(scene, settings)
    except Exception:
        for target, value in previous.items():
            setattr(settings, target, value)
        raise
    return True


def _refuse_narrow_band_conflicts(scene, settings):
    """Re-check the narrow-band admission refusal for an edit to a running solver.

    Admission refuses narrow-band particles with features that keep
    per-particle interior state. Some of those features are live (per-particle
    viscosity) or synchronized (a Scalar field source), so an edit could
    otherwise switch one on under an admitted narrow-band run, unchecked until
    the next Reset. Raising here keeps the solver on its admitted values.
    """
    from .simulation_admission import narrow_band_refusal

    refusal = narrow_band_refusal(settings, getattr(scene, "objects", ()))
    if refusal:
        raise RuntimeError(refusal)


def apply_live_settings_safely(scene, sess: Session | None = None):
    """Contain recoverable RNA translation errors without dropping the solver."""
    sess = sess or session()
    try:
        return _apply_realtime_solver_settings(scene, sess)
    except Exception as exc:  # noqa: BLE001 - RNA/handler boundary must not raise
        sess.set_error(scene, repr(exc))
        try:
            scene.fluidsim.status = f"Live settings error: {exc}"
        except Exception:  # noqa: BLE001
            pass
        _tag_view3d_redraw()
        return False


def apply_reset_solver_settings(scene, sess: Session | None = None):
    """Apply hot and reset values in one bounded pass before state reset."""
    sess = sess or session()
    if not sess.owns_scene(scene):
        return False
    _apply_scene_settings(
        active_domain_settings(scene), sess.solver.settings,
        _LIVE_SETTING_FIELDS | _RESET_SETTING_FIELDS,
        quality_fidelity=_scene_quality_fidelity(scene))
    _apply_gravity(scene, sess.solver.settings)
    _normalize_domain_boundary_settings(sess.solver.settings)
    return True


def _apply_realtime_surface_settings(scene, sess: Session | None = None):
    """Push current surface UI settings into an active solver frame."""
    sess = sess or session()
    if not sess.owns_scene(scene):
        return False
    fs = active_domain_settings(scene)
    solver = sess.solver
    _apply_scene_settings(fs, solver.settings, _SURFACE_SETTING_FIELDS)
    solver.rebuild_surface()
    return True


def _apply_realtime_whitewater_settings(scene, sess: Session | None = None):
    sess = sess or session()
    if not sess.owns_scene(scene):
        return False
    sess.solver.settings.whitewater_enabled = active_domain_settings(scene).whitewater_enabled
    return True


def _is_disposable_start(sess):
    if not sess.active:
        return True
    solver_frame = int(getattr(sess.solver, "frame", 0) or 0)
    return solver_frame <= 0 and sess.last_frame <= sess.start_frame


_BAKE_HOLD_MESSAGE = "A Production Bake is running; changes apply when it ends"


def _bake_refusal() -> str:
    """Why the shared Solver Session must not be touched now, or ``""``.

    Owner decision D2 (2026-10-12): while any Production Bake runs, edits
    that would change the simulation are held, not applied to the baking
    solver; the session is a process singleton, so this spans every scene.
    """
    from . import production_bake

    return _BAKE_HOLD_MESSAGE if production_bake.any_bake_active() else ""


def _apply_pending(scene, requested=None, *, depsgraph=None):
    """Apply a scene's pending transition, clearing it only after success."""
    refusal = _bake_refusal()
    if refusal:
        raise RuntimeError(refusal)
    sess = session()
    state = refresh_pending_state(scene, sess)
    action = state.pending_action
    if action is None:
        return False
    if requested is SceneUpdate.REBUILD:
        action = SceneUpdate.REBUILD
    if requested is SceneUpdate.RESET and action is SceneUpdate.REBUILD:
        state.blocked_reason = "Reinitialize required; reset cannot apply allocation changes"
        _cache_pending_presentation(scene, state)
        raise RuntimeError(state.blocked_reason)
    if requested is SceneUpdate.RESET and not sess.owns_scene(scene):
        state.blocked_reason = "This scene has no active solver to reset"
        _cache_pending_presentation(scene, state)
        raise RuntimeError(state.blocked_reason)
    if (requested is SceneUpdate.REBUILD and sess.active
            and not sess.owns_scene(scene)):
        state.blocked_reason = "Another scene owns the active solver; release it first"
        _cache_pending_presentation(scene, state)
        raise RuntimeError(state.blocked_reason)
    try:
        if action is SceneUpdate.REBUILD:
            sess.initialize(scene, depsgraph=depsgraph)
        else:
            sess.reset(scene, depsgraph=depsgraph)
        refresh_pending_state(scene, sess)
        return True
    except Exception as exc:
        state.pending_action = action
        if not state.pending_reasons:
            state.pending_reasons = ("Pending settings",)
        state.blocked_reason = str(exc)
        _cache_pending_presentation(scene, state)
        raise


def _effect_changes(scene):
    stack = getattr(scene, "fluidsim_effects", None)
    if stack is None:
        return False
    from .effects import scene_effect_instances
    from ..sim.effects.fingerprint import execution_stack_fingerprint

    signature, _ = execution_stack_fingerprint(scene_effect_instances(scene))
    return signature != stack.applied_signature


def changes_require_restart(scene) -> bool:
    """Whether applying current edits would discard owned preview progress."""
    sess = session()
    if not sess.owns_scene(scene) or _is_disposable_start(sess):
        return False
    state = refresh_pending_state(scene, sess)
    return state.pending_action is not None or _effect_changes(scene)


def change_confirmation_token(scene):
    """Bind an interactive restart confirmation to this scene and draft."""
    effects = ()
    if getattr(scene, "fluidsim_effects", None) is not None:
        from .effects import scene_effect_instances
        effects = tuple(item.to_dict() for item in scene_effect_instances(scene))
    return scene_identity(scene), current_interaction_signatures(scene), effects


def apply_changes(scene, *, allow_restart=False, depsgraph=None, force_restart=False) -> bool:
    """Apply one registry-selected transition, including a structural effect draft."""
    from . import playback, production_bake

    if scene.fluidsim.cache_playback_enabled:
        raise RuntimeError("Cache Preview is selected; switch to Live Preview before applying simulation changes")
    sess = session()
    if production_bake.bake_is_active(scene):
        raise RuntimeError("Production Bake owns this scene")
    refusal = _bake_refusal()
    if refusal:
        raise RuntimeError(refusal)
    if sess.active and not sess.owns_scene(scene):
        raise RuntimeError("Another scene owns the solver; release it from that scene first")
    state = refresh_pending_state(scene, sess)
    effect_changes = _effect_changes(scene)
    if not force_restart and state.pending_action is None and not effect_changes:
        return False
    if not allow_restart and (force_restart or changes_require_restart(scene)):
        raise RuntimeError("Restart required: current preview progress will be cleared")
    original_frame = scene.frame_current
    original_solver = sess.solver
    def set_frame(frame):
        setter = getattr(scene, "frame_set", None)
        if callable(setter):
            setter(frame)
        else:
            scene.frame_current = frame
    with playback.suppress_frame_handlers():
        set_frame(scene.frame_start)
        try:
            if not sess.owns_scene(scene):
                sess.initialize(scene, depsgraph=depsgraph)
                changed = True
            elif state.pending_action is not None:
                changed = _apply_pending(scene, depsgraph=depsgraph)
            else:
                sess.reset(scene, depsgraph=depsgraph)
                changed = True
        except Exception:
            if sess.solver is original_solver:
                set_frame(original_frame)
            raise
    return changed


def reinitialize_eligibility(scene):
    if getattr(scene, "fluidsim", None) is None:
        return False, "No FluidSim scene is active"
    refusal = _bake_refusal()
    if refusal:
        return False, refusal
    if pending_presentation(scene)["action"] == "NONE":
        return False, "No pending settings to apply"
    sess = session()
    if sess.active and not sess.owns_scene(scene):
        return False, "Another scene owns the active solver; release it first"
    return True, ""


def reset_eligibility(scene):
    refusal = _bake_refusal()
    if refusal:
        return False, refusal
    sess = session()
    if not sess.active:
        return False, "Initialize the solver first"
    if getattr(scene, "fluidsim", None) is None:
        return False, "No FluidSim scene is active"
    if pending_presentation(scene)["action"] != "RESET_PENDING":
        return False, "No reset-tier settings are pending"
    if not sess.owns_scene(scene):
        return False, "The active solver belongs to another scene"
    return True, ""


def revert_eligibility(scene):
    if getattr(scene, "fluidsim", None) is None:
        return False, "No FluidSim scene is active"
    refusal = _bake_refusal()
    if refusal:
        return False, refusal
    if pending_presentation(scene)["count"] <= 0:
        return False, "No pending settings to revert"
    return True, ""


def apply_pending_reinitialize(scene):
    return _apply_pending(scene, SceneUpdate.REBUILD)


def apply_pending_reset(scene):
    return _apply_pending(scene, SceneUpdate.RESET)


def apply_pending_on_rewind(scene, sess, *, depsgraph=None):
    state = refresh_pending_state(scene, sess)
    if state.pending_action is None:
        return False
    _apply_pending(scene, state.pending_action, depsgraph=depsgraph)
    return True


def _revert_order(snapshot):
    """Snapshot items in a fixed order, the authoritative divisions last.

    ``voxel_size`` is derived from ``resolution_divisions`` and the domain's
    size, so writing it after the divisions would re-derive them. Sorting also
    keeps the restore independent of the string hash seed.
    """
    return sorted(snapshot.items(),
                  key=lambda item: (item[0] == "resolution_divisions", item[0]))


def _restore_applied_domain(scene, scene_fs, state):
    """Put the applied run's domain back and return its settings group.

    Returns ``None`` when that domain no longer exists (deleted since it was
    applied): its values then have no owner, and writing them onto whichever
    domain is selected now would overwrite that domain's own settings.
    """
    if "domain_object" not in state.reinit_snapshot or scene_fs is None:
        return active_domain_settings(scene)
    applied = state.reinit_snapshot["domain_object"]
    try:
        # Any attribute read of a deleted ID raises ReferenceError.
        getattr(applied, "name", None)
        if _stable_value(active_domain_object(scene)) != _stable_value(applied):
            scene_fs.domain_object = applied
    except ReferenceError:
        return None
    return active_domain_settings(scene)


def _restore_value(owner, name, value) -> None:
    """Write one snapshot value back; a datablock deleted since is skipped.

    The snapshot holds datablock wrappers (for example the height-profile
    image), and writing a removed one raises ``ReferenceError``, which would
    otherwise abort the revert with some fields restored and others not.
    """
    try:
        setattr(owner, name, value)
    except ReferenceError:
        pass


def revert_pending_values(scene) -> bool | None:
    """Restore applied RNA values without saving prefs. None means no snapshot exists."""
    state = _interaction_state(scene)
    if state.applied_reset_signature is None:
        return None
    previous_suppress = state.suppress_callbacks
    state.suppress_callbacks = True
    model_changed = False
    live_restored = frozenset()
    try:
        scene_fs = getattr(scene, "fluidsim", None)
        # The applied run's domain is restored first, and its values go to it:
        # a domain selected since then keeps its own settings and transform.
        domain_fs = _restore_applied_domain(scene, scene_fs, state)
        domain = active_domain_object(scene) if domain_fs is not None else None
        # The transform comes back before the resolution fields: ``voxel_size``
        # is derived from ``resolution_divisions`` over the domain's size.
        if domain is not None and state.domain_matrix_snapshot is not None:
            domain.matrix_world = state.domain_matrix_snapshot
        # Restore each snapshot value to the datablock that AUTHORS it (matches
        # where capture_applied_state read it and where the UI writes it), so a
        # revert of a domain-authored edit targets obj.fluidsim_domain.
        for name, value in _revert_order(state.reinit_snapshot):
            if name == "domain_object":
                continue
            owner = _declaring_group(scene_fs, domain_fs, name)
            if owner is not None:
                _restore_value(owner, name, value)
        for name, value in state.reset_snapshot.items():
            owner = _declaring_group(scene_fs, domain_fs, name)
            if owner is not None:
                _restore_value(owner, name, value)
        for obj, values in state.object_reset_snapshot:
            # An object deleted since the snapshot has nothing to restore;
            # skip it and finish the rest of the revert.
            try:
                pg = getattr(obj, "fluidsim", None)
                if pg is not None:
                    for name, value in values.items():
                        setattr(pg, name, value)
            except ReferenceError:
                continue
        # A Quality tier also writes live and surface values (substeps,
        # pressure, surface detail) that the run's snapshots do not hold.
        live_restored = _restore_tier_writes(state, domain)
        model_changed = _read_quality_model(scene) != state.quality_model_snapshot
        _restore_quality_model(scene, state.quality_model_snapshot)
    finally:
        state.suppress_callbacks = previous_suppress
    if model_changed or live_restored:
        # The model decides how authored values reach the solver (legacy
        # multiplier or not), and a tier's live values came back: push the
        # live ones again.
        apply_live_settings_safely(scene, session())
    if live_restored & _SURFACE_SETTING_FIELDS:
        # Surface values are not live settings: rebuild and republish the
        # surface, the same path a surface edit takes.
        request_scene_update(scene, SceneUpdate.SURFACE)
    refresh_pending_state(scene, session())
    if (_configured_device() != state.applied_device
            and state.pending_action is SceneUpdate.REBUILD):
        state.blocked_reason = (
            "Device preference differs from the applied run; change it explicitly "
            "or reinitialize (preferences are never changed automatically)")
        _cache_pending_presentation(scene, state)
    return state.pending_action is None


def _still_owns(sess, scene) -> bool:
    """Whether ``sess`` still owns ``scene``, captured by a debounce timer.

    Undo or a file load can replace the Scene before the timer fires; the edit
    that scheduled the flush went with it, so the flush is dropped.
    """
    try:
        return bool(sess.owns_scene(scene))
    except ReferenceError:
        return False


def _schedule_disposable_apply(scene):
    """Debounce a safe start-state transition with the edited scene captured."""
    state = _interaction_state(scene)
    if state.timer_scheduled:
        return
    timers = getattr(getattr(bpy, "app", None), "timers", None)
    if timers is None or not hasattr(timers, "register"):
        _apply_pending(scene)
        return
    state.timer_scheduled = True

    def flush_scene_pending():
        state.timer_scheduled = False
        sess = session()
        if _still_owns(sess, scene) and _is_disposable_start(sess):
            try:
                _apply_pending(scene)
            except Exception as exc:  # noqa: BLE001 - timer boundary
                sess.set_error(scene, repr(exc))
                scene.fluidsim.status = f"Pending settings apply failed: {exc}"
        _tag_view3d_redraw()
        return None

    timers.register(flush_scene_pending, first_interval=0.05)


def _schedule_capacity_plan_refresh(scene):
    """Debounce heavyweight source/GPU planning outside RNA callbacks."""
    state = _interaction_state(scene)
    if state.capacity_plan_timer_scheduled:
        return
    timers = getattr(getattr(bpy, "app", None), "timers", None)
    if timers is None or not hasattr(timers, "register"):
        return
    state.capacity_plan_timer_scheduled = True

    def flush_capacity_plan():
        state.capacity_plan_timer_scheduled = False
        sess = session()
        if _still_owns(sess, scene):
            try:
                sess.refresh_capacity_plan(scene)
            except Exception as exc:  # noqa: BLE001 - timer boundary
                sess.set_error(scene, repr(exc))
                scene.fluidsim.status = f"Capacity plan refresh failed: {exc}"
        _tag_view3d_redraw()
        return None

    timers.register(flush_capacity_plan, first_interval=0.10)


def update_particle_capacity_policy(scene):
    """Apply growth policy live and keep capacity plan/pending truth scene-owned."""
    sess = session()
    fs = scene.fluidsim
    # Two owners: the growth policy itself is domain-owned (LIVE tier), while
    # ``status`` and the capacity plan below stay scene-owned.
    domain_fs = active_domain_settings(scene)
    if sess.owns_scene(scene):
        sess.solver.settings.auto_grow_particles = bool(
            domain_fs.auto_grow_particles)
        sess.solver.settings.particle_growth_failure_policy = str(
            domain_fs.particle_growth_failure_policy)
        sess.particle_capacity_notice_scene_identity = scene_identity(scene)
        fs.status = sess.particle_capacity_notice_for_scene(scene)
        had_scene_plan = (
            sess.capacity_plan is not None
            and sess.capacity_plan_scene_identity == scene_identity(scene))
        sess.invalidate_capacity_plan_for_scene(scene)
        refresh_pending_state(scene, sess)
        if had_scene_plan:
            _schedule_capacity_plan_refresh(scene)
    else:
        sess.invalidate_capacity_plan_for_scene(scene)
        sess.particle_capacity_notice_scene_identity = scene_identity(scene)
        fs.status = sess.particle_capacity_notice_for_scene(scene)
    _tag_view3d_redraw()


def _record_publication_warning(scene, sess, publication) -> bool:
    warning = str(getattr(publication, "warning", "") or "")
    if not warning:
        return False
    sess.set_error(scene, warning)
    scene.fluidsim.status = f"Output published with warning: {warning}"
    return True


_IMMEDIATE_OUTPUT_TIERS = frozenset({
    SettingTier.OUTPUT, SettingTier.SURFACE, SettingTier.WHITEWATER})


def edit_outcome(scene, name: str, label: str = "") -> tuple[bool, str]:
    """``(applied now, message)`` for an edit to ``name`` that was just written.

    For adapters (the Liquid Deck palette) that tell the user what an edit did:
    the decision follows :func:`request_scene_update`, so they render it rather
    than rebuilding it from tiers. ``applied now`` is true when the edit reached
    the running simulation or its outputs straight away; otherwise ``message``
    says why not or when it applies.
    """
    label = label or name
    refusal = _bake_refusal()
    if refusal:
        return False, refusal
    tier = SETTING_TRANSITION_REGISTRY.get(name)
    if tier in _IMMEDIATE_OUTPUT_TIERS:
        # Output settings refresh existing outputs with or without a solver.
        return True, ""
    try:
        sess = session()
        owned = sess.owns_scene(scene)
    except Exception:  # noqa: BLE001 - no session module means no solver
        sess, owned = None, False
    next_run = f"{label} is set; it takes effect on the next run"
    if tier in {SettingTier.LIVE, SettingTier.SYNC}:
        return (True, "") if owned else (False, next_run)
    if tier in {SettingTier.RESET, SettingTier.REINITIALIZE}:
        if owned and _is_disposable_start(sess):
            return True, ""  # applied at once: nothing has been simulated yet
        if owned:
            presentation = pending_presentation(scene)
            if presentation["action"] != "NONE":
                return False, (f"{presentation['summary']}; "
                               f"{presentation['reason_detail']}")
    return False, next_run


def request_scene_update(scene, action: SceneUpdate):
    """Apply property changes immediately where the live session allows it."""
    from . import output_publication

    sess = session()
    if not isinstance(action, SceneUpdate):
        action = SceneUpdate(action)
    state = _interaction_state(scene)
    if state.suppress_callbacks:
        return
    reason = _SCENE_UPDATE_REASONS[action]
    refusal = _bake_refusal()
    if refusal and sess.owns_scene(scene):
        # The baking solver keeps its admitted settings (its cache identity);
        # the held edits reach the preview when the bake's restore
        # re-initializes it from the authored settings.
        # Output-only settings still refresh the existing objects, without
        # reading the solver, as they do with no session.
        try:
            if action in {SceneUpdate.RESET, SceneUpdate.REBUILD}:
                refresh_pending_state(scene, sess)
            elif action in {SceneUpdate.OUTPUT, SceneUpdate.SURFACE,
                            SceneUpdate.WHITEWATER}:
                output_publication.refresh_existing_output_settings(scene)
            scene.fluidsim.status = refusal
        finally:
            _tag_view3d_redraw()
        return
    if not sess.owns_scene(scene):
        try:
            if action in {SceneUpdate.RESET, SceneUpdate.REBUILD}:
                state = refresh_pending_state(scene, sess)
                if state.pending_action is not None:
                    scene.fluidsim.status = (
                        f"{_pending_label(state.pending_action).replace('_', ' ').title()}: "
                        + ", ".join(state.pending_reasons))
            elif action in {
                SceneUpdate.OUTPUT,
                SceneUpdate.SURFACE,
                SceneUpdate.WHITEWATER,
            }:
                if scene.fluidsim.cache_playback_enabled:
                    from . import playback

                    playback.refresh_current_cache_output(scene)
                    return
                # Cache/export playback leaves Blender output objects behind
                # even when no live solver session exists. Keep their material
                # and visibility settings responsive without inventing geometry.
                publication = output_publication.refresh_existing_output_settings(
                    scene
                )
                warning = str(getattr(publication, "warning", "") or "")
                scene.fluidsim.status = warning or reason
            elif action not in {SceneUpdate.RESET, SceneUpdate.REBUILD}:
                scene.fluidsim.status = reason
        finally:
            _tag_view3d_redraw()
        return

    if action in {SceneUpdate.RESET, SceneUpdate.REBUILD}:
        state = refresh_pending_state(scene, sess)
        if state.pending_action is None:
            return
        if _is_disposable_start(sess):
            _schedule_disposable_apply(scene)
        else:
            scene.fluidsim.status = (
                f"{_pending_label(state.pending_action).replace('_', ' ').title()}: "
                + ", ".join(state.pending_reasons))
            _tag_view3d_redraw()
        return
    if action is SceneUpdate.LIVE:
        # Successful slider ticks preserve the useful frame-statistics status;
        # only a contained error replaces it with an actionable message.
        apply_live_settings_safely(scene, sess)
    elif action is SceneUpdate.SYNC:
        try:
            _refuse_narrow_band_conflicts(scene, sess.solver.settings)
        except RuntimeError as exc:
            sess.set_error(scene, str(exc))
            scene.fluidsim.status = f"Scene sync refused: {exc}"
        else:
            sess.sync_scene(scene)
    elif action is SceneUpdate.SURFACE:
        _apply_realtime_surface_settings(scene, sess)
        output_publication.prepare_outputs(scene)
        publication = output_publication.update_outputs(
            scene, sess, force_surface=True
        )
        _record_publication_warning(scene, sess, publication)
    elif action is SceneUpdate.WHITEWATER:
        _apply_realtime_whitewater_settings(scene, sess)
        output_publication.prepare_outputs(scene)
        publication = output_publication.update_outputs(scene, sess)
        _record_publication_warning(scene, sess, publication)
    elif action is SceneUpdate.OUTPUT:
        output_publication.prepare_outputs(scene)
        publication = output_publication.update_outputs(
            scene, sess, force_surface=True
        )
        _record_publication_warning(scene, sess, publication)
    _tag_view3d_redraw()


# Pending Settings handlers


@persistent
def _on_interaction_state_update(*args):
    """Refresh cached pending UI state after undo, drivers, or scripts."""
    scene = args[0] if args and hasattr(args[0], "fluidsim") else getattr(
        bpy.context, "scene", None)
    if scene is None:
        return
    state = _INTERACTION_STATES.get(scene_identity(scene))
    if state is not None:
        refresh_pending_state(scene, session())


@persistent
def _on_load_pre(_filepath):
    from . import playback
    from .output_publication import clear_deferred_outputs

    global _presentation_epoch

    playback.clear_cache_cursors()
    clear_deferred_outputs()
    session().force_release()
    _INTERACTION_STATES.clear()
    _presentation_epoch = _new_presentation_epoch()


def register_handlers():
    from ..unregister_guard import handler_registration

    handlers = bpy.app.handlers
    with handler_registration((
        (getattr(handlers, "depsgraph_update_post", None), _on_interaction_state_update),
        (getattr(handlers, "undo_post", None), _on_interaction_state_update),
        (getattr(handlers, "load_pre", None), _on_load_pre),
    )):
        pass


def _remove_handlers():
    for name in ("depsgraph_update_post", "undo_post", "load_pre"):
        handlers = getattr(bpy.app.handlers, name, None)
        if handlers is None:
            continue
        for fn in list(handlers):
            if getattr(fn, "__module__", "") == __name__:
                handlers.remove(fn)


def unregister_handlers():
    _remove_handlers()
    _INTERACTION_STATES.clear()
