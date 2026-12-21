"""Scene-aware Quality tiers: the one owner of writing a tier into a domain.

Choosing Draft, Preview, Final or Ultra writes the tier's recipe
(:func:`sim.quality_contract.tier_settings`) into the active domain's authored
settings, sized for that domain. Custom writes nothing and keeps hand-set values.

Files saved before 4.2 used Quality as a hidden multiplier applied when the
solver read the settings. Those files open unchanged: a scene keeps the old
multiplier until a tier is chosen in 4.2, which writes real values and stamps
the scene (``QUALITY_MODEL_KEY``) so the multiplier is gone for good.
"""

from __future__ import annotations

from typing import Any

QUALITY_MODEL_KEY = "fluidsim_quality_model"
EXPLICIT_QUALITY_MODEL = 2
# Written on open to a scene saved by FluidSim 1.1-3.x (no scene stamp): it
# keeps the old multiplier and is never mistaken for a new scene.
LEGACY_QUALITY_MODEL = 1
# On the domain object: the tier and the exact values it last wrote there, so
# hand edits are judged against what was applied (not a recipe recomputed from
# values a liquid changed since) and re-selecting a domain keeps its edits.
TIER_BASELINE_KEY = "fluidsim_tier_baseline"
# A scene tuned on purpose (a demo): its own values for its tier. Only the
# Edited-by-hand badge reads it; the baseline above keeps the recipe values.
ADOPTED_VALUES_KEY = "fluidsim_tier_adopted"

_APPLYING = False


def _stamped(scene) -> bool:
    try:
        return int(scene.get(QUALITY_MODEL_KEY, 0)) >= EXPLICIT_QUALITY_MODEL
    except (AttributeError, TypeError, ValueError):
        return False


def _new_scene(scene) -> bool:
    """A scene never saved with FluidSim has no old Quality behaviour to keep."""
    try:
        if scene.get(QUALITY_MODEL_KEY) is not None:
            return False  # stamped 4.2, or an old FluidSim scene marked on open
    except (AttributeError, TypeError):
        return False
    try:
        from .file_compat import scene_saved_by_fluidsim

        return scene_saved_by_fluidsim(scene) is False
    except Exception:  # noqa: BLE001 - no bpy / stand-in scene: treat as old
        return False


def is_explicit(scene) -> bool:
    """True when tiers write real values: a tier was chosen in 4.2, or the
    scene is new (never saved with FluidSim). Older saved scenes keep the
    hidden multiplier until a tier is chosen."""
    return _stamped(scene) or _new_scene(scene)


def stamp_new_scenes(scenes) -> None:
    """Called before saving, so a new scene stays on real values once reopened."""
    for scene in scenes:
        if getattr(scene, "library", None) is None and not _stamped(scene) and _new_scene(scene):
            stamp_explicit(scene)


def mark_loaded_scenes(scenes) -> None:
    """On open or append: an unstamped scene holding FluidSim data was saved by
    1.1-3.x, so it keeps the old Quality multiplier."""
    from .file_compat import scene_has_fluidsim_data, scene_saved_by_fluidsim

    for scene in scenes:
        if getattr(scene, "library", None) is not None:
            continue
        try:
            if scene.get(QUALITY_MODEL_KEY) is not None:
                continue
        except (AttributeError, TypeError):
            continue
        if scene_saved_by_fluidsim(scene) is False and scene_has_fluidsim_data(scene):
            try:
                scene[QUALITY_MODEL_KEY] = LEGACY_QUALITY_MODEL
            except (TypeError, AttributeError):
                pass


def stamp_explicit(scene) -> None:
    try:
        scene[QUALITY_MODEL_KEY] = EXPLICIT_QUALITY_MODEL
    except (TypeError, AttributeError):  # read-only or stand-in scene
        pass


def _domain_size(scene) -> tuple[float, float, float]:
    from .solver_settings import domain_bounds

    lo, hi = domain_bounds(scene)
    return tuple(max(float(b) - float(a), 1.0e-6) for a, b in zip(lo, hi, strict=True))


def _oriented_extents(obj):
    """``obj``'s size along its own axes, in world units, and those axes in
    world space. A rotated thin emitter keeps its real thickness, which a
    world-aligned bounding box would lose."""
    matrix = obj.matrix_world
    corners = list(obj.bound_box)
    local = [max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)]
    basis = matrix.to_3x3()
    axes = []
    extents = []
    for i in range(3):
        column = [basis[row][i] for row in range(3)]
        length = sum(v * v for v in column) ** 0.5
        extents.append(local[i] * length)
        axes.append(tuple(v / length for v in column) if length > 0.0 else (0.0, 0.0, 0.0))
    return tuple(extents), tuple(axes)


def _emitting_object(obj, settings):
    """``(object, thickness, region)`` for this source, as the solver reads
    it: a mesh, point or volume source may point at another object, a rasterized point
    source is as thick as its points (twice their radius) and a mesh shell as
    its band (twice the Surface Thickness). Directly appended points and an
    unset band have no thickness to keep (None); otherwise the object's own
    size decides (0.0). ``region`` is the region kind it emits from."""
    from .scene_inputs import legacy_region_kinds

    if int(getattr(settings, "source_ui_schema_version", 0) or 0) >= 3:
        region = getattr(settings, "source_region_kind", "ANALYTIC")
    else:
        region = legacy_region_kinds(settings)[0]
    if region == "MESH_SOLID":
        return getattr(settings, "mesh_object", None) or obj, 0.0, region
    if region == "MESH_SHELL":
        # A shell emits a band either side of the surface; with no band set
        # the solver uses half a cell, which any cell size meets.
        band = float(getattr(settings, "mesh_surface_thickness", 0.0) or 0.0)
        return (getattr(settings, "mesh_object", None) or obj,
                (2.0 * band if band > 0.0 else None), region)
    if region == "VOLUME_GRID":
        return getattr(settings, "volume_input_object", None) or obj, 0.0, region
    if region == "POINTS":
        points = getattr(settings, "point_input_object", None) or obj
        if getattr(settings, "point_source_representation", "DIRECT_APPEND") == "DIRECT_APPEND":
            return points, None, region
        return points, 2.0 * float(getattr(settings, "point_rasterize_radius", 0.1)), region
    return obj, 0.0, "ANALYTIC"


def _emits_liquid(scene, settings) -> bool:
    """False for a shape or mesh source whose Fill Target resolves to zero:
    the solver skips it (source_execution._prepare_legacy_emission)."""
    from .scene_inputs import _effective_source_target

    try:
        return int(_effective_source_target(scene, settings)) > 0
    except Exception:  # an unreadable target: keep the source, as before
        return True


def _analytic_extents(settings, dims):
    """The size, on the object's own axes, of the analytic shape the solver
    emits: a sphere's radius and a cylinder's, cone's or pyramid's base are
    half the object's largest dimension (scene_inputs.gather_sources)."""
    shape = getattr(settings, "shape", "BOX")
    widest = max(dims)
    if shape == "SPHERE":
        return (widest, widest, widest)
    if shape in {"CYLINDER", "CONE", "PYRAMID"}:
        return (widest, widest, dims[2])
    return dims


def scene_scale(scene):
    """What a tier reads from the scene: the thinnest emitter, the liquid the
    shot is expected to hold, the fastest launch speed, the frame time, and
    how fast this machine's last run was. Unknowns stay None."""
    from ..sim.quality_contract import SceneScale
    from .scene_access import active_domain_settings

    try:
        render = scene.render
        fps = float(render.fps) / float(render.fps_base or 1.0)
        frames = max(1, int(scene.frame_end) - int(scene.frame_start) + 1)
        objects = tuple(scene.objects)
    except (AttributeError, TypeError, ValueError, ZeroDivisionError):
        return SceneScale()
    domain = active_domain_settings(scene)
    try:
        time_scale, cfl = float(domain.time_scale), float(domain.cfl)
    except (AttributeError, TypeError, ValueError):
        time_scale, cfl = 1.0, 1.0
    frame_time = time_scale / fps if fps > 0.0 else 1.0 / 24.0
    try:  # the gravity the solver applies (solver_settings.apply_gravity)
        if domain.use_scene_gravity and getattr(scene, "use_gravity", False):
            gravity = tuple(float(v) for v in scene.gravity)
        else:
            gravity = tuple(float(v) for v in domain.gravity)
        if len(gravity) != 3:
            gravity = None
    except (AttributeError, TypeError, ValueError):
        gravity = None
    duration = frame_time * frames
    thinnest = None
    volume = 0.0
    top_speed = None
    for obj in objects:
        settings = getattr(obj, "fluidsim", None)
        try:
            # The same sources the solver gathers: enabled and shown in the viewport.
            # A legacy field-mode source drives a field and emits no liquid.
            if (settings is None or settings.role != "SOURCE" or not settings.enabled
                    or getattr(obj, "hide_viewport", False)
                    or getattr(settings, "source_mode", "PARTICLES") == "FIELD"):
                continue
            source, thickness, region = _emitting_object(obj, settings)
            if region in {"ANALYTIC", "MESH_SOLID", "MESH_SHELL"} and not _emits_liquid(scene, settings):
                continue
            dims, axes = _oriented_extents(source)
            if region == "ANALYTIC":
                dims = _analytic_extents(settings, dims)
            if thickness:
                # Rasterized points and shell bands reach past the object's own
                # bounds by half the thickness each side (a single point too).
                dims = tuple(d + thickness for d in dims)
            velocity = tuple(float(v) for v in settings.initial_velocity)
            speed = float(sum(v * v for v in velocity) ** 0.5)
            filling = settings.emission_mode == "INITIAL_FILL"
        except (AttributeError, TypeError, ValueError, ZeroDivisionError):
            continue
        across = dims
        if not filling and speed > 0.0:
            # A pour's width is across its flow, not along it.
            along = max(range(3), key=lambda i: abs(sum(a * v for a, v in zip(axes[i], velocity, strict=True))))
            across = tuple(d for i, d in enumerate(dims) if i != along)
        # A launch speed counts even when there is no width (a single point).
        top_speed = speed if top_speed is None else max(top_speed, speed)
        widths = sorted(d for d in across if d > 1.0e-6)
        if not widths:
            continue
        if thickness is not None:
            thin = min(widths[0], thickness) if thickness > 0.0 else widths[0]
            thinnest = thin if thinnest is None else min(thinnest, thin)
        if filling:
            volume += dims[0] * dims[1] * dims[2]
        else:  # a pour: its opening times how far the liquid travels
            area = widths[0] * (widths[1] if len(widths) > 1 else widths[0])
            volume += area * max(speed, 0.5) * duration
    try:  # the domain's Height source launches liquid too (gather_height_source)
        if domain.height_enabled:
            speed = float(sum(float(v) * float(v) for v in domain.height_velocity) ** 0.5)
            top_speed = speed if top_speed is None else max(top_speed, speed)
    except (AttributeError, TypeError, ValueError):
        pass
    from ..sim.quality_contract import frame_cost_ms

    factor = None
    fs = getattr(scene, "fluidsim", None)
    try:
        step_ms, particles, steps = (float(fs.stat_step_ms), int(fs.stat_particles),
                                     int(fs.stat_substeps))
        if step_ms > 0.0 and particles > 0 and steps > 0:
            factor = step_ms / frame_cost_ms(particles, steps)
    except (AttributeError, TypeError, ValueError, ZeroDivisionError):
        pass
    return SceneScale(thinnest_emitter=thinnest, liquid_volume=volume or None,
                      top_speed=top_speed, frame_time=frame_time, cfl=cfl,
                      speed_factor=factor, gravity=gravity)


def _tier_inputs(scene, tier: str | None):
    from ..sim.quality_contract import TIER_RECIPES
    from .scene_access import active_domain_settings

    fs = getattr(scene, "fluidsim", None)
    tier = str(tier or getattr(fs, "quality", "CUSTOM")).upper()
    if tier not in TIER_RECIPES:
        return None
    domain = active_domain_settings(scene)
    sampling = float(getattr(domain, "particles_per_voxel", 8) or 8)
    small_steps = bool(getattr(domain, "viscosity_enabled", False)
                       or getattr(domain, "surface_tension_enabled", False))
    return tier, sampling, small_steps


def recipe_for(scene, tier: str | None = None) -> dict[str, Any] | None:
    """The settings ``tier`` (default: the scene's) would write, or None for Custom."""
    from ..sim.quality_contract import tier_settings

    inputs = _tier_inputs(scene, tier)
    if inputs is None:
        return None
    tier, sampling, small_steps = inputs
    return tier_settings(tier, _domain_size(scene), particles_per_voxel=sampling,
                         needs_small_steps=small_steps, scale=scene_scale(scene))


def _baseline_owner(scene):
    from .scene_access import active_domain_object

    return active_domain_object(scene)


def applied_baseline(scene) -> dict[str, Any] | None:
    """``{"tier": ..., "settings": {...}}`` last written to the active domain."""
    import json

    owner = _baseline_owner(scene)
    try:
        raw = owner.get(TIER_BASELINE_KEY) if owner is not None else None
        data = json.loads(raw) if raw else None
    except (AttributeError, TypeError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("settings"), dict):
        return None
    return data


def _store_baseline(scene, tier: str, settings: dict[str, Any]) -> None:
    import json

    owner = _baseline_owner(scene)
    try:
        if owner is not None:
            owner[TIER_BASELINE_KEY] = json.dumps(
                {"tier": tier, "settings": settings}, sort_keys=True)
    except (TypeError, AttributeError):  # read-only or stand-in object
        pass


def adopt_current_values(scene) -> bool:
    """Keep the active domain's current values as its tier's starting point.

    For scenes tuned by hand on purpose, such as the shipped demos: a fresh
    one is then not shown as edited, and Reset or another tier still writes
    the recipe. Custom or a missing domain: nothing changes.
    """
    from .scene_access import active_domain_settings

    recipe = recipe_for(scene)
    domain = active_domain_settings(scene)
    if recipe is None or domain is None:
        return False
    import json

    stamp_explicit(scene)
    owner = _baseline_owner(scene)
    try:
        owner[ADOPTED_VALUES_KEY] = json.dumps(
            {"tier": _scene_tier(scene),
             "settings": {name: getattr(domain, name) for name in recipe
                          if hasattr(domain, name)}}, sort_keys=True)
    except (TypeError, AttributeError):  # read-only or stand-in object
        return False
    return True


def _adopted_values(scene) -> dict[str, Any]:
    """The scene's own tuned values for its current tier, or {}."""
    import json

    owner = _baseline_owner(scene)
    try:
        raw = owner.get(ADOPTED_VALUES_KEY) if owner is not None else None
        data = json.loads(raw) if raw else None
    except (AttributeError, TypeError, ValueError):
        return {}
    if (not isinstance(data, dict) or data.get("tier") != _scene_tier(scene)
            or not isinstance(data.get("settings"), dict)):
        return {}
    return data["settings"]


def _same(current, value) -> bool:
    if isinstance(value, float):
        try:
            return abs(float(current) - value) <= 1e-4 * max(1.0, abs(value))
        except (TypeError, ValueError):
            return False
    return current == value


def _scene_tier(scene) -> str:
    return str(getattr(getattr(scene, "fluidsim", None), "quality", "CUSTOM")).upper()


def apply_tier(scene, tier: str | None = None) -> tuple[str, ...]:
    """Write ``tier`` (default: the scene's) into the active domain; return changed names.

    Custom, a missing domain, or a re-entrant call writes nothing. The scene is
    stamped either way, so the legacy multiplier never stacks on a tier.
    """
    global _APPLYING
    from .scene_access import active_domain_settings

    if _APPLYING:
        return ()
    stamp_explicit(scene)
    recipe = recipe_for(scene, tier)
    domain = active_domain_settings(scene)
    if recipe is None or domain is None:
        return ()
    changed = []
    written = {}
    prior = {}
    _APPLYING = True
    try:
        for name, value in recipe.items():
            if not hasattr(domain, name):
                continue
            before = getattr(domain, name)
            if before != value:
                prior[name] = before
                setattr(domain, name, value)
                changed.append(name)
            # Read back: RNA may round (voxel_size is derived from divisions).
            written[name] = getattr(domain, name)
    finally:
        _APPLYING = False
    _note_for_revert(scene, prior, written)
    _store_baseline(scene, str(tier or _scene_tier(scene)).upper(), written)
    return tuple(changed)


def _note_for_revert(scene, prior: dict[str, Any], written: dict[str, Any]) -> None:
    """Tell the pending-settings owner what this tier overwrote, so Revert can
    put every tier-written value back, not only the rebuild/reset ones."""
    owner = _baseline_owner(scene)
    if owner is None:
        return
    try:
        baseline_before = owner.get(TIER_BASELINE_KEY)
        adopted_before = owner.get(ADOPTED_VALUES_KEY)
    except (AttributeError, TypeError):
        baseline_before = adopted_before = None
    try:
        from .pending_settings import note_tier_writes

        note_tier_writes(scene, owner, {name: (prior[name], written.get(name))
                                        for name in prior}, baseline_before, adopted_before)
    except Exception:  # noqa: BLE001 - no bpy / stand-in scene: nothing to revert
        pass
    # The tier replaced the scene's own tuning: it no longer excuses those values.
    try:
        if adopted_before is not None:
            del owner[ADOPTED_VALUES_KEY]
    except (AttributeError, TypeError, KeyError):
        pass


def _hand_edits(domain, baseline) -> dict[str, Any]:
    """Values on ``domain`` that differ from what its last tier wrote."""
    edits = {}
    for name, value in ((baseline or {}).get("settings") or {}).items():
        if name == "voxel_size" or not hasattr(domain, name):
            continue  # derived from resolution_divisions and the domain size
        current = getattr(domain, name)
        if isinstance(value, float):
            if abs(float(current) - value) > 1e-4 * max(1.0, abs(value)):
                edits[name] = current
        elif current != value:
            edits[name] = current
    return edits


def follow_liquid_substeps(scene, before_recipe) -> bool:
    """After a liquid is applied, move only the tier's substep cap with it.

    Viscosity and surface tension need at least ``SMALL_STEP_MAX_SUBSTEPS``;
    the rest of the tier (resolution, reserve, pressure, surface) and any hand
    edits stay. The cap moves to the tier's value for the new liquid only when
    it still holds the applied tier value, or when the liquid needs more.
    Custom and old files: no change.
    """
    from ..sim.quality_contract import SMALL_STEP_MAX_SUBSTEPS
    from .scene_access import active_domain_settings

    if not is_explicit(scene) or before_recipe is None:
        return False
    after = recipe_for(scene)
    domain = active_domain_settings(scene)
    if after is None or domain is None or not hasattr(domain, "max_substeps"):
        return False
    baseline = applied_baseline(scene)
    base_settings = (baseline or {}).get("settings") or {}
    applied_cap = base_settings.get("max_substeps", before_recipe["max_substeps"])
    current = domain.max_substeps
    wanted = after["max_substeps"]
    needs_small = bool(getattr(domain, "viscosity_enabled", False)
                       or getattr(domain, "surface_tension_enabled", False))
    move = current == applied_cap or (needs_small and current < SMALL_STEP_MAX_SUBSTEPS)
    if not move or current == wanted:
        return False
    domain.max_substeps = wanted
    if baseline is not None:
        base_settings["max_substeps"] = wanted
        _store_baseline(scene, baseline.get("tier", _scene_tier(scene)), base_settings)
    return True


def edited_settings(scene) -> tuple[str, ...]:
    """Tier settings the artist has changed by hand since the tier was applied.

    Compared with the values the tier last wrote to this domain; without that
    record, with a fresh recipe. Empty for Custom, legacy (multiplier) scenes
    and scenes without a domain.
    """
    from .scene_access import active_domain_settings

    if not is_explicit(scene):
        return ()
    domain = active_domain_settings(scene)
    if domain is None:
        return ()
    baseline = applied_baseline(scene)
    if baseline is not None and baseline.get("tier") == _scene_tier(scene):
        reference = baseline["settings"]
    else:
        try:
            reference = recipe_for(scene)
        except (ValueError, KeyError):
            return ()
    if reference is None:
        return ()
    adopted = _adopted_values(scene)
    edited = []
    for name, value in reference.items():
        current = getattr(domain, name, value)
        if _same(current, value):
            continue
        if name in adopted and _same(current, adopted[name]):
            continue  # the scene's own tuning, not a hand edit
        edited.append(name)
    return tuple(edited)


def tier_summary(scene) -> str:
    """One short sidebar line for the scene's tier, or '' when there is nothing to say."""
    from ..sim.quality_contract import tier_summary as summary
    from .scene_access import active_domain_settings

    inputs = _tier_inputs(scene, None)
    if inputs is None or active_domain_settings(scene) is None:
        return ""
    tier, sampling, small_steps = inputs
    size = _domain_size(scene)
    # What will run: the authored Resolution, which a hand edit or a demo's
    # own tuning may have moved away from the tier's.
    domain = active_domain_settings(scene)
    try:
        divisions = int(domain.resolution_divisions)
    except (AttributeError, TypeError, ValueError):
        divisions = 0
    try:
        bounds = (int(domain.min_substeps), int(domain.max_substeps))
    except (AttributeError, TypeError, ValueError):
        bounds = None
    cell = max(size) / divisions if divisions > 0 else None
    try:
        return summary(tier, size, scene_scale(scene), particles_per_voxel=sampling,
                       needs_small_steps=small_steps, cell_size=cell,
                       substep_bounds=bounds)
    except ValueError:
        return ""


def tier_notice(scene) -> str:
    """A short warning when the scene bent the tier (thin emitter, grid or
    particle limit), or ''."""
    from ..sim.quality_contract import tier_notice as notice
    from .scene_access import active_domain_settings

    inputs = _tier_inputs(scene, None)
    if inputs is None or active_domain_settings(scene) is None:
        return ""
    tier, sampling, _small = inputs
    try:
        return notice(tier, _domain_size(scene), scene_scale(scene),
                      particles_per_voxel=sampling)
    except ValueError:
        return ""


def _restoring(scene) -> bool:
    """A rollback or revert is putting saved values back; do not overwrite them."""
    try:
        from .pending_settings import callbacks_suppressed

        return callbacks_suppressed(scene)
    except Exception:  # noqa: BLE001 - no bpy / stand-in scene: nothing is restoring
        return False


def on_quality_changed(scene) -> None:
    """``quality`` update callback body: write the chosen tier into the domain."""
    if not _restoring(scene):
        apply_tier(scene)


def on_domain_assigned(scene) -> None:
    """``domain_object`` update callback body.

    A tier picked before any domain existed stamps the scene but has nothing to
    write; the domain assigned later (Domain picker, Use Active as Domain) gets
    that tier now. A domain that already got this tier keeps its values and
    hand edits, so switching domains back and forth never resets one. A domain
    that got another tier moves to this one but keeps its hand edits. Legacy
    (unstamped) scenes and Custom are left alone.
    """
    global _APPLYING
    from .scene_access import active_domain_settings

    if not is_explicit(scene) or _restoring(scene):
        return
    baseline = applied_baseline(scene)
    if baseline is not None and baseline.get("tier") == _scene_tier(scene):
        return
    domain = active_domain_settings(scene)
    edits = _hand_edits(domain, baseline) if domain is not None else {}
    apply_tier(scene)
    if not edits or _APPLYING:
        return
    _APPLYING = True
    try:
        for name, value in edits.items():
            setattr(domain, name, value)
    finally:
        _APPLYING = False
