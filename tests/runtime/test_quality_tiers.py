"""Scene-aware Quality tiers: sized to the domain, written as real values.

Tyler (Dec 2026): presets were "not scene-aware adaptive, and inconsistent
across demos and domain sizes". A tier is now a recipe sized to the domain's
shape, written into the domain's real settings, so every demo at the same tier
gets the same look for its size and the panel shows what will actually run.
"""

from __future__ import annotations

import json
import math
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
    for size in (CUBE, LONG_TANK, (0.3, 0.3, 0.4), (20.0, 8.0, 2.0)):
        cells = [qc.plan_tier(tier, size).cell_size for tier in qc.QUALITY_TIERS]
        assert cells == sorted(cells, reverse=True), size


def test_a_tier_is_one_real_world_cell_size():
    """Tyler's model: the same tier gives the same cell on a small and a big
    domain, so a bigger domain gets more cells, not coarser ones."""
    for tier in qc.QUALITY_TIERS:
        cell = qc.TIER_RECIPES[tier].cell_size
        small = qc.plan_tier(tier, (0.4, 0.4, 0.4))
        big = qc.plan_tier(tier, (4.0, 4.0, 4.0))
        assert small.cell_size == pytest.approx(cell, rel=0.15)
        assert big.cell_size == pytest.approx(cell, rel=0.02)
        assert big.divisions == pytest.approx(10 * small.divisions, rel=0.15)


def test_a_thin_emitter_gets_enough_cells_across():
    milk = qc.SceneScale(thinnest_emitter=0.012, liquid_volume=0.0005, top_speed=1.0)
    for tier in qc.QUALITY_TIERS:
        plan = qc.plan_tier(tier, (0.3, 0.3, 0.4), milk)
        recipe = qc.TIER_RECIPES[tier]
        assert 0.012 / plan.cell_size >= recipe.cells_across_emitter - 1e-6
        assert "emitter" in plan.limits
    wide = qc.plan_tier("PREVIEW", (5.6, 2.0, 1.6), qc.SceneScale(thinnest_emitter=0.6))
    assert "emitter" not in wide.limits


def test_the_grid_and_particle_pool_stay_within_their_limits():
    huge = qc.plan_tier("ULTRA", (40.0, 10.0, 10.0), qc.SceneScale(liquid_volume=2000.0))
    assert huge.divisions == qc.MAX_TIER_DIVISIONS
    assert huge.reserve == qc.MAX_PARTICLE_RESERVE
    assert {"grid", "particles"} <= set(huge.limits)
    assert "coarser" in qc.tier_notice("ULTRA", (40.0, 10.0, 10.0),
                                            qc.SceneScale(liquid_volume=2000.0))
    assert qc.tier_notice("DRAFT", CUBE) == ""


def test_the_reserve_follows_the_liquid_the_emitters_hold():
    less = qc.plan_tier("PREVIEW", CUBE, qc.SceneScale(liquid_volume=0.05))
    more = qc.plan_tier("PREVIEW", CUBE, qc.SceneScale(liquid_volume=0.5))
    assert more.particles == pytest.approx(10 * less.particles, rel=0.01)
    assert more.reserve > less.reserve


def test_substeps_follow_the_cfl_rule():
    """Finer cells or faster liquid need more steps; the solver's cap allows it."""
    coarse = qc.plan_tier("DRAFT", CUBE)
    fine = qc.plan_tier("FINAL", CUBE)
    assert fine.expected_substeps > coarse.expected_substeps
    fast = qc.plan_tier("DRAFT", CUBE, qc.SceneScale(top_speed=20.0))
    assert fast.expected_substeps > coarse.expected_substeps
    assert all(qc.plan_tier(t, (20.0, 8.0, 20.0)).max_substeps <= qc.MAX_TIER_SUBSTEPS
               for t in qc.QUALITY_TIERS)


def test_the_frame_time_uses_the_cost_this_machine_measured():
    default = qc.plan_tier("PREVIEW", CUBE)
    measured = qc.plan_tier("PREVIEW", CUBE, qc.SceneScale(speed_factor=2.0))
    assert measured.frame_ms == pytest.approx(2 * default.frame_ms)


def test_the_cost_model_matches_the_live_runs():
    """Live on the RTX 4080 SUPER (two windows sharing it): Dam Break at 2 cm
    took 60-120 ms a frame, Milk Pour at 4 mm 150-230 ms."""
    assert 60.0 <= qc.frame_cost_ms(864_000, 12) <= 120.0
    assert 110.0 <= qc.frame_cost_ms(88_000, 32) <= 230.0
    # A small scene still pays for its steps.
    assert qc.frame_cost_ms(1_000, 30) > 100.0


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
    assert line.startswith("2.0 cm cells · ≈") and line.endswith("/frame")
    assert "\n" not in line and len(line) <= 36  # fits the sidebar
    for tier in qc.QUALITY_TIERS:
        for size, scale in ((CUBE, None), ((0.3, 0.3, 0.4), qc.SceneScale(thinnest_emitter=0.01)),
                            ((40.0, 10.0, 10.0), qc.SceneScale(liquid_volume=2000.0))):
            assert len(qc.tier_notice(tier, size, scale)) <= 38  # fits the sidebar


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
    scene.fluidsim.quality = "DRAFT"  # a cap below the small-step floor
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
    assert scene.domain.max_substeps == qc.tier_settings("DRAFT", LONG_TANK)["max_substeps"]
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


class _Matrix:
    """A world matrix stand-in: a 3x3 rotation and scale (no translation needed)."""

    def __init__(self, rows=((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))):
        self.rows = rows

    def to_3x3(self):
        return self.rows


def _rotated_z(degrees):
    import math

    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return _Matrix(((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0)))


def _box_object(role, lo, hi, *, mode="INITIAL_FILL", velocity=(0.0, 0.0, 0.0), enabled=True,
                matrix=None, hidden=False):
    corners = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return SimpleNamespace(
        bound_box=corners, matrix_world=matrix or _Matrix(), hide_viewport=hidden,
        fluidsim=SimpleNamespace(role=role, enabled=enabled, emission_mode=mode,
                                 initial_velocity=velocity))


def test_the_scene_scale_reads_emitters_frame_time_and_measured_cost(scene):
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 48
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    scene.objects = (
        _box_object("SOURCE", (0, 0, 0), (0.5, 0.4, 0.2)),  # a fill: 0.04 m3
        _box_object("SOURCE", (0, 0, 1.0), (0.012, 0.012, 1.01),  # a pour, 1.2 cm wide
                    mode="CONTINUOUS_INFLOW", velocity=(0.0, 0.0, -0.6)),
        _box_object("SOURCE", (0, 0, 0), (0.001, 1, 1), enabled=False),  # ignored
        _box_object("SOURCE", (0, 0, 0), (0.001, 1, 1), hidden=True),  # not gathered either
        _box_object("COLLIDER", (0, 0, 0), (0.001, 1, 1)),  # ignored
    )
    scene.fluidsim.stat_step_ms, scene.fluidsim.stat_particles = 40.0, 100_000
    scene.fluidsim.stat_substeps = 4
    scale = quality_tiers.scene_scale(scene)
    assert scale.thinnest_emitter == pytest.approx(0.012)
    assert scale.top_speed == pytest.approx(0.6)
    assert scale.frame_time == pytest.approx(1.0 / 24.0)
    pour = 0.012 * 0.012 * 0.6 * 48 / 24.0
    assert scale.liquid_volume == pytest.approx(0.04 + pour)
    assert scale.speed_factor == pytest.approx(40.0 / qc.frame_cost_ms(100_000, 4))


def test_a_scene_without_render_settings_falls_back_to_defaults(scene):
    assert quality_tiers.scene_scale(scene) == qc.SceneScale()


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


def test_a_rotated_thin_emitter_keeps_its_real_thickness(scene):
    """Codex finding on PR #113: a world-aligned box would call a 12 mm sheet
    turned 45 degrees 0.7 m thick."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    scene.objects = (_box_object("SOURCE", (0, 0, 0), (0.012, 1.0, 1.0),
                                 matrix=_rotated_z(45.0)),)
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.012)
    # A rotated pour: its width is measured across the flow (here along local X).
    scene.objects = (_box_object("SOURCE", (0, 0, 0), (0.5, 0.02, 0.03),
                                 mode="CONTINUOUS_INFLOW", matrix=_rotated_z(90.0),
                                 velocity=(0.0, -1.0, 0.0)),)
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.02)


def test_a_mesh_source_is_measured_by_the_mesh_it_points_at(scene):
    """Codex finding on PR #113: the solver emits from ``mesh_object``, so a
    1 m owner pointing at a 12 mm sheet is a 12 mm emitter."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    sheet = _box_object("NONE", (0, 0, 0), (0.012, 1.0, 1.0))
    owner = _box_object("SOURCE", (0, 0, 0), (1.0, 1.0, 1.0))
    owner.fluidsim.source_ui_schema_version = 5
    owner.fluidsim.source_region_kind = "MESH_SOLID"
    owner.fluidsim.mesh_object = sheet
    scene.objects = (owner,)
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.012)
    # A shell emits a band either side of the surface: 6 mm each way is 12 mm.
    owner.fluidsim.mesh_object = _box_object("NONE", (0, 0, 0), (1.0, 1.0, 1.0))
    owner.fluidsim.source_region_kind = "MESH_SHELL"
    owner.fluidsim.mesh_surface_thickness = 0.006
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.012)
    owner.fluidsim.mesh_surface_thickness = 0.0  # half a cell: any size meets it
    assert quality_tiers.scene_scale(scene).thinnest_emitter is None
    owner.fluidsim.source_region_kind = "ANALYTIC"  # a box: the owner itself emits
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(1.0)


def test_point_and_volume_sources_are_measured_as_the_solver_emits_them(scene):
    """Codex finding on PR #113: rasterized points are as thick as their
    radius allows, not as big as the cloud they spread over."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    owner = _box_object("SOURCE", (0, 0, 0), (1.0, 1.0, 1.0))
    owner.fluidsim.source_ui_schema_version = 5
    owner.fluidsim.source_region_kind = "POINTS"
    owner.fluidsim.point_source_representation = "RASTERIZED_REGION"
    owner.fluidsim.point_rasterize_radius = 0.006
    scene.objects = (owner,)
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.012)
    # A single rasterized point has no extent of its own: its radius decides.
    owner.fluidsim.point_input_object = _box_object("NONE", (0, 0, 0), (0, 0, 0))
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.012)
    # Directly appended points add particles as they are: no emitter to resolve.
    owner.fluidsim.point_source_representation = "DIRECT_APPEND"
    assert quality_tiers.scene_scale(scene).thinnest_emitter is None
    # A volume source emits from its volume object.
    owner.fluidsim.source_region_kind = "VOLUME_GRID"
    owner.fluidsim.volume_input_object = _box_object("NONE", (0, 0, 0), (0.02, 1.0, 1.0))
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.02)


def test_the_summary_shows_the_resolution_that_will_run(scene):
    """Codex finding on PR #113: a hand-set Resolution changes the cell size shown."""
    quality_tiers.apply_tier(scene)
    assert quality_tiers.tier_summary(scene).startswith("2.0 cm cells")
    scene.domain.resolution_divisions = 100  # 4 m long tank: 4 cm cells
    assert quality_tiers.tier_summary(scene).startswith("4.0 cm cells")


def test_the_summary_counts_the_authored_substep_limits(scene):
    """CodeRabbit finding on PR #113: Min = Max = 1 runs one substep a frame."""
    quality_tiers.apply_tier(scene)
    planned = qc.plan_tier("PREVIEW", LONG_TANK, quality_tiers.scene_scale(scene))
    scene.domain.min_substeps = scene.domain.max_substeps = 1
    one = qc.plan_tier("PREVIEW", LONG_TANK, quality_tiers.scene_scale(scene),
                       substep_bounds=(1, 1))
    assert one.frame_ms < planned.frame_ms
    assert one.frame_ms == pytest.approx(qc.frame_cost_ms(min(one.particles, one.reserve), 1))
    assert quality_tiers.tier_summary(scene) == qc.tier_summary(
        "PREVIEW", LONG_TANK, quality_tiers.scene_scale(scene),
        cell_size=max(LONG_TANK) / scene.domain.resolution_divisions, substep_bounds=(1, 1))


def test_a_plan_never_goes_finer_than_the_solvers_smallest_cell():
    """CodeRabbit finding on PR #113: the solver clamps cells at MIN_VOXEL_SIZE."""
    scale = qc.SceneScale(thinnest_emitter=1.0e-4)
    plan = qc.plan_tier("PREVIEW", (0.02, 0.02, 0.02), scale)
    assert plan.cell_size >= qc.MIN_VOXEL_SIZE - 1e-12
    assert plan.divisions == 200
    assert "smallest" in plan.limits
    # A domain smaller than the minimum divisions of smallest cells.
    tiny = qc.plan_tier("PREVIEW", (0.0004, 0.0004, 0.0004), scale)
    assert tiny.cell_size == pytest.approx(qc.MIN_VOXEL_SIZE)
    notice = qc.tier_notice("PREVIEW", (0.02, 0.02, 0.02), scale)
    assert notice == "Emitter thinner than the finest cells" and len(notice) <= 38


def test_free_fall_follows_the_gravity_the_solver_applies():
    """Codex finding on PR #113: sideways gravity falls along the long side."""
    flat = (4.0, 1.0, 0.1)
    down = qc.plan_tier("PREVIEW", flat, qc.SceneScale())
    sideways = qc.plan_tier("PREVIEW", flat, qc.SceneScale(gravity=(-9.81, 0.0, 0.0)))
    speed = (2.0 * 9.81 * 4.0) ** 0.5
    assert sideways.expected_substeps == math.ceil(speed / 24.0 / sideways.cell_size - 1e-9)
    assert sideways.expected_substeps > down.expected_substeps
    assert sideways.max_substeps >= sideways.expected_substeps
    # No gravity: only the emitters' own speed counts.
    still = qc.plan_tier("PREVIEW", flat, qc.SceneScale(gravity=(0.0, 0.0, 0.0)))
    assert still.expected_substeps == 1


def test_the_scene_scale_reads_the_gravity_the_solver_uses(scene):
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    scene.objects = ()
    scene.domain.use_scene_gravity, scene.domain.gravity = False, (-9.81, 0.0, 0.0)
    scene.use_gravity, scene.gravity = True, (0.0, 0.0, -3.0)
    assert quality_tiers.scene_scale(scene).gravity == (-9.81, 0.0, 0.0)
    scene.domain.use_scene_gravity = True
    assert quality_tiers.scene_scale(scene).gravity == (0.0, 0.0, -3.0)


def test_a_legacy_field_source_emits_no_liquid(scene):
    """Codex finding on PR #113: a field-mode SOURCE drives a field only."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    field = _box_object("SOURCE", (0, 0, 0), (0.001, 1.0, 1.0))
    field.fluidsim.source_mode = "FIELD"
    scene.objects = (field,)
    scale = quality_tiers.scene_scale(scene)
    assert scale.thinnest_emitter is None and scale.liquid_volume is None


def test_analytic_shapes_are_measured_as_the_solver_builds_them(scene):
    """Codex finding on PR #113: a sphere's radius is half the largest side."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    source = _box_object("SOURCE", (0, 0, 0), (0.001, 1.0, 1.0))
    scene.objects = (source,)
    source.fluidsim.shape = "SPHERE"
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(1.0)
    source.fluidsim.shape = "CYLINDER"  # a 1 m disc, as tall as the object
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(1.0)
    source.fluidsim.shape = "BOX"
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.001)


def test_a_single_direct_point_still_counts_its_launch_speed(scene):
    """Codex finding on PR #113: no width, but its speed sets the substeps."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    point = _box_object("SOURCE", (0, 0, 0), (0, 0, 0), velocity=(10.0, 0.0, 0.0))
    point.fluidsim.source_ui_schema_version = 5
    point.fluidsim.source_region_kind = "POINTS"
    point.fluidsim.point_source_representation = "DIRECT_APPEND"
    scene.objects = (point,)
    scale = quality_tiers.scene_scale(scene)
    assert scale.top_speed == pytest.approx(10.0) and scale.thinnest_emitter is None


def test_a_source_with_no_fill_target_emits_no_liquid(scene, monkeypatch):
    """Codex finding on PR #113: a zero Fill Target source is skipped by the solver."""
    from fluidSim_warp_blender51.blender import scene_inputs

    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    scene.objects = (_box_object("SOURCE", (0, 0, 0), (0.001, 1.0, 1.0)),)
    monkeypatch.setattr(scene_inputs, "_effective_source_target", lambda s, pg: 0)
    assert quality_tiers.scene_scale(scene).thinnest_emitter is None
    monkeypatch.setattr(scene_inputs, "_effective_source_target", lambda s, pg: 8)
    assert quality_tiers.scene_scale(scene).thinnest_emitter == pytest.approx(0.001)


def test_a_height_source_launch_speed_sets_the_substeps(scene):
    """Codex finding on PR #113: the domain's Height source launches liquid too."""
    scene.render = SimpleNamespace(fps=24, fps_base=1.0)
    scene.frame_start, scene.frame_end = 1, 24
    scene.domain.time_scale, scene.domain.cfl = 1.0, 1.0
    scene.objects = ()
    scene.domain.height_enabled, scene.domain.height_velocity = True, (10.0, 0.0, 0.0)
    assert quality_tiers.scene_scale(scene).top_speed == pytest.approx(10.0)
    scene.domain.height_enabled = False
    assert quality_tiers.scene_scale(scene).top_speed is None
