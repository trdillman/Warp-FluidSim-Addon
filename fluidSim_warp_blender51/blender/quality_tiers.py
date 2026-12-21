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
    return tuple(max(float(b) - float(a), 1.0e-6) for a, b in zip(lo, hi))


def recipe_for(scene, tier: str | None = None) -> dict[str, Any] | None:
    """The settings ``tier`` (default: the scene's) would write, or None for Custom."""
    from ..sim.quality_contract import TIER_RECIPES, tier_settings
    from .scene_access import active_domain_settings

    fs = getattr(scene, "fluidsim", None)
    tier = str(tier or getattr(fs, "quality", "CUSTOM")).upper()
    if tier not in TIER_RECIPES:
        return None
    domain = active_domain_settings(scene)
    sampling = float(getattr(domain, "particles_per_voxel", 8) or 8)
    small_steps = bool(getattr(domain, "viscosity_enabled", False)
                       or getattr(domain, "surface_tension_enabled", False))
    return tier_settings(tier, _domain_size(scene), particles_per_voxel=sampling,
                         needs_small_steps=small_steps)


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
    from ..sim.quality_contract import TIER_RECIPES, tier_summary as summary
    from .scene_access import active_domain_settings

    fs = getattr(scene, "fluidsim", None)
    tier = str(getattr(fs, "quality", "CUSTOM")).upper()
    if tier not in TIER_RECIPES or active_domain_settings(scene) is None:
        return ""
    try:
        return summary(tier, _domain_size(scene))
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
