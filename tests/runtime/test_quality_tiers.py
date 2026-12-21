"""Scene-aware Quality tiers: sized to the domain, written as real values.

Tyler (Dec 2026): presets were "not scene-aware adaptive, and inconsistent
across demos and domain sizes". A tier is now a recipe sized to the domain's
shape, written into the domain's real settings, so every demo at the same tier
gets the same look for its size and the panel shows what will actually run.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fluidSim_warp_blender51.blender import quality_tiers
from fluidSim_warp_blender51.sim import quality_contract as qc

ROOT = Path(__file__).resolve().parents[2]
PRESETS = ROOT / "fluidSim_warp_blender51" / "resources" / "presets"

CUBE = (1.0, 1.0, 1.0)
LONG_TANK = (4.0, 1.0, 1.0)


def test_tiers_get_finer_in_order_for_any_domain():
    for size in (CUBE, LONG_TANK, (0.1, 0.1, 0.3), (20.0, 8.0, 2.0)):
        divisions = [qc.tier_divisions(tier, size) for tier in qc.QUALITY_TIERS]
        assert divisions == sorted(divisions) and len(set(divisions)) == 4, size


def test_divisions_ignore_scale_and_follow_shape():
    """The same shape at any size gets the same cell count: that is consistency."""
    for tier in qc.QUALITY_TIERS:
        small = qc.tier_divisions(tier, (0.4, 0.1, 0.1))
        big = qc.tier_divisions(tier, (40.0, 10.0, 10.0))
        assert small == big
    # A long, thin domain gets more cells along its long side, never past the cap.
    assert qc.tier_divisions("PREVIEW", LONG_TANK) > qc.tier_divisions("PREVIEW", CUBE)
    assert qc.shape_boost((100.0, 0.01, 0.01)) == qc.MAX_SHAPE_BOOST
    assert qc.shape_boost(CUBE) == 1.0
    assert all(qc.tier_divisions(t, (100.0, 0.01, 0.01)) <= qc.MAX_TIER_DIVISIONS
               for t in qc.QUALITY_TIERS)


def test_tier_settings_cover_every_tier_owned_field_and_nothing_else():
    for tier in qc.QUALITY_TIERS:
        settings = qc.tier_settings(tier, LONG_TANK)
        assert set(settings) <= qc.TIER_OWNED_SETTINGS
        assert settings["auto_grow_particles"] is True
        assert settings["min_substeps"] <= settings["max_substeps"]
        assert qc.MIN_PARTICLE_RESERVE <= settings["max_particles"] <= qc.MAX_PARTICLE_RESERVE
    with pytest.raises(KeyError):
        qc.tier_settings("CUSTOM", CUBE)


def test_thick_or_sticky_liquids_get_room_for_small_steps():
    plain = qc.tier_settings("DRAFT", CUBE)
    small = qc.tier_settings("DRAFT", CUBE, needs_small_steps=True)
    assert small["max_substeps"] >= qc.SMALL_STEP_MAX_SUBSTEPS > plain["max_substeps"]


def test_tier_summary_is_one_short_plain_line():
    line = qc.tier_summary("PREVIEW", LONG_TANK)
    assert f"{qc.tier_divisions('PREVIEW', LONG_TANK)} cells across" in line and "\n" not in line and len(line) <= 60


class _Scene(dict):
    """A scene stand-in: ID properties live in the dict, settings on attributes."""

    def __init__(self, quality, domain):
        super().__init__()
        self.fluidsim = SimpleNamespace(quality=quality)
        self.domain = domain


@pytest.fixture
def scene(monkeypatch):
    from fluidSim_warp_blender51.blender import scene_access, solver_settings

    domain = SimpleNamespace(
        particles_per_voxel=8.0, viscosity_enabled=False, surface_tension_enabled=False,
        **{name: None for name in qc.TIER_OWNED_SETTINGS},
    )
    scn = _Scene("PREVIEW", domain)
    scn.domain_obj = {}  # the domain object's ID properties
    monkeypatch.setattr(scene_access, "active_domain_settings",
                        lambda s: getattr(s, "domain", None))
    monkeypatch.setattr(scene_access, "active_domain_object",
                        lambda s: s.domain_obj if getattr(s, "domain", None) is not None else None)
    monkeypatch.setattr(solver_settings, "domain_bounds",
                        lambda s: ((0.0, 0.0, 0.0), LONG_TANK))
    return scn


def test_choosing_a_tier_writes_real_values_and_stamps_the_scene(scene):
    assert not quality_tiers.is_explicit(scene)
    changed = quality_tiers.apply_tier(scene)
    assert quality_tiers.is_explicit(scene)
    assert "resolution_divisions" in changed
    assert scene.domain.resolution_divisions == qc.tier_divisions("PREVIEW", LONG_TANK)
    assert quality_tiers.edited_settings(scene) == ()
    # Applying again changes nothing.
    assert quality_tiers.apply_tier(scene) == ()


def test_hand_edits_are_reported_and_reset_restores_the_tier(scene):
    quality_tiers.apply_tier(scene)
    scene.domain.resolution_divisions = 300
    scene.domain.pressure_iterations = 999
    assert set(quality_tiers.edited_settings(scene)) == {
        "resolution_divisions", "pressure_iterations"}
    quality_tiers.apply_tier(scene)
    assert quality_tiers.edited_settings(scene) == ()


def test_custom_writes_nothing(scene):
    scene.fluidsim.quality = "CUSTOM"
    assert quality_tiers.apply_tier(scene) == ()
    assert scene.domain.resolution_divisions is None
    assert quality_tiers.edited_settings(scene) == ()
    assert quality_tiers.tier_summary(scene) == ""


def test_old_files_keep_the_multiplier_until_a_tier_is_chosen(scene):
    from fluidSim_warp_blender51.blender.solver_settings import scene_quality_fidelity

    scene.fluidsim.quality = "FINAL"
    assert scene_quality_fidelity(scene) == 2.0  # pre-4.2 behaviour, unchanged
    assert quality_tiers.edited_settings(scene) == ()  # no "edited" nag on old files
    quality_tiers.apply_tier(scene)
    assert scene_quality_fidelity(scene) == 1.0  # real values, no hidden multiplier


def test_built_in_liquids_set_behaviour_only():
    """A liquid says how it behaves; Quality says how fine. They never overlap."""
    from fluidSim_warp_blender51.presets.library import LIQUID_EXCLUDED_SETTINGS

    shared_base = {"sample_type", "flip_ratio", "cfl", "particle_radius_scale",
                   "surface_enabled", "viscosity_enabled", "surface_tension_enabled",
                   "whitewater_enabled"}
    files = sorted(PRESETS.glob("*.json"))
    assert len(files) == 8
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        settings = payload["settings"]
        assert LIQUID_EXCLUDED_SETTINGS.isdisjoint(settings), path.name
        assert shared_base <= set(settings), (path.name, shared_base - set(settings))
        assert len(payload["description"]) <= 90, path.name


def test_a_tier_picked_before_the_domain_reaches_the_domain_later(scene):
    """Review finding on PR #109: Final picked first, domain assigned after."""
    domain = scene.domain
    scene.domain = None
    scene.fluidsim.quality = "FINAL"
    assert quality_tiers.apply_tier(scene) == ()  # nothing to write yet
    assert quality_tiers.is_explicit(scene)
    scene.domain = domain  # Domain picker / Use Active as Domain
    quality_tiers.on_domain_assigned(scene)
    assert domain.resolution_divisions == qc.tier_divisions("FINAL", LONG_TANK)


def test_assigning_a_domain_leaves_old_files_and_custom_alone(scene):
    quality_tiers.on_domain_assigned(scene)  # legacy: never stamped
    assert scene.domain.resolution_divisions is None
    quality_tiers.stamp_explicit(scene)
    scene.fluidsim.quality = "CUSTOM"
    quality_tiers.on_domain_assigned(scene)
    assert scene.domain.resolution_divisions is None


def test_domain_assignment_is_wired_to_the_tier_hook():
    import ast

    tree = ast.parse((ROOT / "fluidSim_warp_blender51" / "properties.py").read_text("utf-8"))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.AnnAssign)
                and isinstance(n.target, ast.Name) and n.target.id == "domain_object")
    update = next(k.value for k in node.annotation.keywords if k.arg == "update")
    assert update.id == "_domain_object_changed"


def test_rollback_restoring_the_domain_keeps_restored_values(scene, monkeypatch):
    """Review finding on PR #109: a failed Quick setup restores the domain under
    suppressed callbacks; the tier must not overwrite the restored hand edits."""
    quality_tiers.apply_tier(scene)
    scene.domain.pressure_iterations = 777
    monkeypatch.setattr(quality_tiers, "_restoring", lambda s: True)
    quality_tiers.on_domain_assigned(scene)
    quality_tiers.on_quality_changed(scene)
    assert scene.domain.pressure_iterations == 777
    monkeypatch.setattr(quality_tiers, "_restoring", lambda s: False)
    quality_tiers.on_quality_changed(scene)  # picking the tier again resets it
    assert scene.domain.pressure_iterations != 777


def test_applying_a_liquid_keeps_hand_edits_and_only_moves_the_substep_cap(scene):
    """Review finding on PR #109: Apply Liquid must not reset the tier."""
    quality_tiers.apply_tier(scene)
    scene.domain.resolution_divisions = 300  # hand edit
    before = quality_tiers.recipe_for(scene)
    scene.domain.viscosity_enabled = True  # e.g. Honey
    assert quality_tiers.follow_liquid_substeps(scene, before) is True
    assert scene.domain.max_substeps >= qc.SMALL_STEP_MAX_SUBSTEPS
    assert scene.domain.resolution_divisions == 300
    # Back to plain water: the raised cap returns to the tier's value.
    before = quality_tiers.recipe_for(scene)
    scene.domain.viscosity_enabled = False
    assert quality_tiers.follow_liquid_substeps(scene, before) is True
    assert scene.domain.max_substeps == qc.tier_settings("PREVIEW", LONG_TANK)["max_substeps"]
    # A hand-set cap is kept when the liquid does not need more.
    scene.domain.max_substeps = 9
    before = quality_tiers.recipe_for(scene)
    assert quality_tiers.follow_liquid_substeps(scene, before) is False
    assert scene.domain.max_substeps == 9


def test_new_scenes_use_real_values_and_keep_them_after_saving(scene, monkeypatch):
    """Review finding on PR #109: a new scene (default Preview) must get the
    tier when a domain is added, without the artist re-picking Preview."""
    monkeypatch.setattr(quality_tiers, "_new_scene", lambda s: True)
    assert quality_tiers.is_explicit(scene)
    quality_tiers.on_domain_assigned(scene)
    assert scene.domain.resolution_divisions == qc.tier_divisions("PREVIEW", LONG_TANK)
    quality_tiers.stamp_new_scenes([scene])  # save_pre
    monkeypatch.setattr(quality_tiers, "_new_scene", lambda s: False)  # reopened
    assert quality_tiers.is_explicit(scene)



def test_switching_domains_back_keeps_each_domains_hand_edits(scene):
    """Review finding on PR #109: re-selecting a domain must not reset it."""
    first, first_obj = scene.domain, scene.domain_obj
    quality_tiers.apply_tier(scene)
    first.pressure_iterations = 777
    second = SimpleNamespace(**vars(first))
    second.resolution_divisions = None
    scene.domain, scene.domain_obj = second, {}
    quality_tiers.on_domain_assigned(scene)  # a new domain gets the tier
    assert second.resolution_divisions == qc.tier_divisions("PREVIEW", LONG_TANK)
    scene.domain, scene.domain_obj = first, first_obj
    quality_tiers.on_domain_assigned(scene)  # back to the first: kept
    assert first.pressure_iterations == 777
    # A different tier picked while the other domain was active does reach
    # it, but its hand edit stays (CodeRabbit finding on PR #109).
    scene.domain, scene.domain_obj = second, {}
    scene.fluidsim.quality = "DRAFT"
    quality_tiers.on_quality_changed(scene)
    scene.domain, scene.domain_obj = first, first_obj
    quality_tiers.on_domain_assigned(scene)
    assert first.resolution_divisions == qc.tier_divisions("DRAFT", LONG_TANK)
    assert first.pressure_iterations == 777
    assert quality_tiers.edited_settings(scene) == ("pressure_iterations",)


def test_a_liquid_that_changes_particles_per_cell_is_not_a_hand_edit(scene):
    """Review finding on PR #109: Honey changes Particles/Cell, which changes a
    fresh recipe's reserve, but nothing was edited by hand."""
    quality_tiers.apply_tier(scene)
    before = quality_tiers.recipe_for(scene)
    scene.domain.particles_per_voxel = 10.0
    scene.domain.viscosity_enabled = True
    quality_tiers.follow_liquid_substeps(scene, before)
    assert quality_tiers.edited_settings(scene) == ()


def test_plain_liquid_keeps_a_hand_set_cap_even_on_ultra(scene):
    """Review finding on PR #109: Ultra's cap is already 12, so the tier value
    alone must not decide that the liquid needs small steps."""
    scene.fluidsim.quality = "ULTRA"
    quality_tiers.apply_tier(scene)
    scene.domain.max_substeps = 9
    before = quality_tiers.recipe_for(scene)
    assert quality_tiers.follow_liquid_substeps(scene, before) is False
    assert scene.domain.max_substeps == 9


def test_old_saved_liquids_drop_quality_owned_keys(tmp_path):
    from fluidSim_warp_blender51.presets import library

    preset = library.PresetV1.from_dict({
        **library.load_preset("BUILTIN:honey", directory=tmp_path).to_dict(),
        "id": "old_user", "name": "Old",
    })
    payload = preset.to_dict()
    payload["settings"] = {**payload["settings"], "resolution_divisions": 300,
                           "pressure_iterations": 999}
    stripped = library.without_quality_settings(library.PresetV1.from_dict(payload))
    assert library.LIQUID_EXCLUDED_SETTINGS.isdisjoint(stripped.settings)
    assert stripped.settings["viscosity_enabled"] is True
    quality_only = library.PresetV1.from_dict({
        **payload, "settings": {"resolution_divisions": 64}})
    assert library.without_quality_settings(quality_only) is None


def test_a_demo_tuned_by_hand_is_not_shown_as_edited(scene):
    """Tyler's live run: a freshly built demo read "Edited by hand". The demo
    builder keeps its tuned values as the tier's starting point on save."""
    quality_tiers.apply_tier(scene)
    scene.domain.max_substeps = 16  # the demo's own tuning
    scene.domain.max_particles = 600_000
    assert quality_tiers.edited_settings(scene)

    assert quality_tiers.adopt_current_values(scene) is True
    assert quality_tiers.is_explicit(scene)
    assert quality_tiers.edited_settings(scene) == ()
    scene.domain.pressure_iterations = 999  # a real edit still shows
    assert quality_tiers.edited_settings(scene) == ("pressure_iterations",)
    quality_tiers.apply_tier(scene)  # Reset still writes the recipe
    assert scene.domain.max_substeps == quality_tiers.recipe_for(scene)["max_substeps"]


def test_adopting_values_leaves_custom_alone(scene):
    scene.fluidsim.quality = "CUSTOM"
    assert quality_tiers.adopt_current_values(scene) is False
    assert not quality_tiers.is_explicit(scene)


def test_applying_a_liquid_keeps_a_demos_tuned_substep_cap(scene):
    """CodeRabbit finding on PR #112: adopted demo values must not become the
    recipe baseline, or Apply Liquid would pull a tuned cap down to the tier's."""
    quality_tiers.apply_tier(scene)
    recipe_cap = scene.domain.max_substeps
    scene.domain.max_substeps = 16  # the demo's own tuning
    quality_tiers.adopt_current_values(scene)
    before = quality_tiers.recipe_for(scene)
    assert quality_tiers.follow_liquid_substeps(scene, before) is False  # plain Water
    assert scene.domain.max_substeps == 16
    assert quality_tiers.applied_baseline(scene)["settings"]["max_substeps"] == recipe_cap
    assert quality_tiers.edited_settings(scene) == ()


def test_adopted_values_only_count_for_their_own_tier(scene):
    quality_tiers.apply_tier(scene)
    scene.domain.max_substeps = 16
    quality_tiers.adopt_current_values(scene)
    scene.fluidsim.quality = "FINAL"
    quality_tiers.apply_tier(scene)
    scene.domain.max_substeps = 16  # a hand edit on Final
    assert quality_tiers.edited_settings(scene) == ("max_substeps",)


def test_reapplying_the_tier_retires_the_demos_own_values(scene):
    """Codex finding on PR #112: after Reset, re-typing the demo's old value
    by hand is a real hand edit."""
    quality_tiers.apply_tier(scene)
    recipe_cap = scene.domain.max_substeps
    scene.domain.max_substeps = 16
    quality_tiers.adopt_current_values(scene)
    quality_tiers.apply_tier(scene)  # Reset to Preview
    assert scene.domain.max_substeps == recipe_cap
    assert quality_tiers.ADOPTED_VALUES_KEY not in scene.domain_obj
    scene.domain.max_substeps = 16
    assert quality_tiers.edited_settings(scene) == ("max_substeps",)
