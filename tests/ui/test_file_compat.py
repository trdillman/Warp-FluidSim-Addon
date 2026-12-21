"""2.0 recognizes .blend files saved before FluidSim 1.1 and says so.

Before 1.1 the domain settings lived on the scene group; 1.1 moved them onto
the domain object and stamped ``schema_version = 1``. 2.0 reads only the
domain object, so a file that skipped 1.1 must be flagged, not silently opened
with default settings.
"""

from types import SimpleNamespace

import pytest

from test_operator_panel_behavior import _install_bpy_stub, _reload_module


def _scene(stored, effects=None):
    groups = {"fluidsim": stored}
    if effects is not None:
        groups["fluidsim_effects"] = effects
    return SimpleNamespace(
        name="Scene",
        bl_system_properties_get=lambda: None if stored is None else groups)


def _file_compat(monkeypatch):
    _install_bpy_stub(monkeypatch)
    return _reload_module("fluidSim_warp_blender51.blender.file_compat")


def test_pre_bridge_file_is_flagged(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    assert file_compat.is_pre_bridge_scene(_scene({"voxel_size": 0.037, "status": "Idle"}))
    assert file_compat.is_pre_bridge_scene(
        _scene({"voxel_size": 0.037, "schema_version": 0}))


def test_files_saved_by_1_1_or_later_are_not_flagged(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    # 1.1 moved the values and stamped 1; the stale scene copy stays behind.
    assert not file_compat.is_pre_bridge_scene(
        _scene({"voxel_size": 0.037, "schema_version": 1}))
    # A file authored in 1.1 or 2.0 stores only scene-level settings.
    assert not file_compat.is_pre_bridge_scene(_scene({"status": "Idle", "live": True}))
    assert not file_compat.is_pre_bridge_scene(_scene({}))
    assert not file_compat.is_pre_bridge_scene(_scene(None))
    assert not file_compat.is_pre_bridge_scene(SimpleNamespace(name="no system props"))


def test_snippets_1_1_never_copied_are_flagged(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    snippets = [{"kernel_name": "legacy"}]
    unmigrated = _scene({"schema_version": 1, "snippets": snippets})
    assert file_compat.has_unmigrated_snippets(unmigrated)
    assert file_compat.is_pre_bridge_scene(unmigrated)
    assert file_compat.has_unmigrated_snippets(
        _scene({"schema_version": 1, "snippets": snippets}, {"migration_complete": 0}))


def test_snippets_1_1_copied_or_no_snippets_are_not_flagged(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    migrated = _scene({"schema_version": 1, "snippets": [{"kernel_name": "legacy"}]},
                      {"migration_complete": 1})
    assert not file_compat.has_unmigrated_snippets(migrated)
    assert not file_compat.is_pre_bridge_scene(migrated)
    assert not file_compat.has_unmigrated_snippets(_scene({"snippets": []}))
    assert not file_compat.has_unmigrated_snippets(_scene({"status": "Idle"}))
    assert not file_compat.has_unmigrated_snippets(_scene(None))
    assert not file_compat.has_unmigrated_snippets(SimpleNamespace(name="no system props"))


def test_admission_refuses_unmigrated_snippets(monkeypatch):
    import pytest

    file_compat = _file_compat(monkeypatch)
    effects = _reload_module("fluidSim_warp_blender51.blender.effects")
    scene = _scene({"schema_version": 1, "snippets": [{"kernel_name": "legacy"}]})
    with pytest.raises(RuntimeError, match="Custom Warp Snippets were not carried over"):
        effects.build_effect_stack_for_admission(scene)
    assert "re-save this file in FluidSim 1.1" in file_compat.UNMIGRATED_SNIPPETS_MESSAGE


def test_detection_keys_are_exactly_the_domain_only_settings(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    domain_only = file_compat._domain_only_fields()
    assert "voxel_size" in domain_only
    assert "domain_object" not in domain_only
    assert domain_only == (set(properties.FLUIDSIM_PG_domain.__annotations__)
                           - set(properties.FLUIDSIM_PG_scene.__annotations__))


def test_writing_a_setting_to_the_wrong_group_raises(monkeypatch):
    """A 1.x-style ``scene.fluidsim.voxel_size = x`` must not silently no-op.

    Blender accepts any Python attribute on a PropertyGroup instance, so
    without the guard the write reads back as if it worked and never reaches
    the solver (validate_phase3_blender.py did exactly this).
    """
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    scene = properties.FLUIDSIM_PG_scene()
    domain = properties.FLUIDSIM_PG_domain()
    for name in ("voxel_size", "surface_enabled", "surface_attribute_velocity"):
        with pytest.raises(AttributeError, match=f"'{name}'.*domain_object.fluidsim_domain"):
            setattr(scene, name, 1)
    with pytest.raises(AttributeError, match="'show_surface'.*scene.fluidsim"):
        domain.show_surface = True
    scene.show_surface = True
    domain.voxel_size = 0.1
    assert (scene.show_surface, domain.voxel_size) == (True, 0.1)


def test_load_handler_registers_once_and_unregisters(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    load_post = []
    monkeypatch.setattr(file_compat, "bpy", SimpleNamespace(
        app=SimpleNamespace(handlers=SimpleNamespace(load_post=load_post))))
    file_compat.register_handlers()
    file_compat.register_handlers()
    assert load_post.count(file_compat._on_load_post) == 1
    file_compat.unregister_handlers()
    assert file_compat._on_load_post not in load_post


def test_setup_and_physics_panels_draw_the_warning():
    from pathlib import Path

    blender = Path(__file__).resolve().parents[2] / "fluidSim_warp_blender51" / "blender"
    for name in ("ui_scene.py", "ui_physics.py"):
        assert "file_compat.draw_pre_bridge_warning(layout" in (
            blender / name).read_text(encoding="utf-8"), name


def _particle_mode_scene(stored_index):
    seen = {}

    class _Group:
        def __setattr__(self, name, value):
            seen[name] = value

    scene = SimpleNamespace(
        name="Scene", fluidsim=_Group(),
        bl_system_properties_get=lambda: {"fluidsim": {"particle_attribute_mode": stored_index}})
    return scene, seen


def test_removed_time_offset_particle_mode_falls_back_to_none(monkeypatch):
    file_compat = _file_compat(monkeypatch)
    from fluidSim_warp_blender51.properties import PARTICLE_ATTR_ITEMS

    assert "TIME_OFFSET" not in [item[0] for item in PARTICLE_ATTR_ITEMS]
    stale, stale_seen = _particle_mode_scene(len(PARTICLE_ATTR_ITEMS))
    valid, valid_seen = _particle_mode_scene(len(PARTICLE_ATTR_ITEMS) - 1)
    assert file_compat.migrate_removed_particle_color_mode([stale, valid]) == 1
    assert stale_seen == {"particle_attribute_mode": "NONE"}
    assert valid_seen == {}


def _source_group(role, **overrides):
    values = dict(
        role=role, enabled=True, source_ui_schema_version=4,
        source_mode="PARTICLES", source_region_kind="ANALYTIC",
        sink_region_kind="ANALYTIC", field_region_kind="ANALYTIC",
        mesh_evaluation_mode="FIRST_SIM_FRAME",
        source_sampling_mode="INHERIT", source_sampling_multiplier=1.0)
    values.update(overrides)
    return SimpleNamespace(fluidsim=SimpleNamespace(**values), library=None)


def _sources_module(monkeypatch):
    _install_bpy_stub(monkeypatch)
    return _reload_module("fluidSim_warp_blender51.blender.sources")


def test_saved_native_sources_keep_animating_after_the_first_frame_fix(monkeypatch):
    """B47: pre-fix point/volume/field sources stored First Sim Frame but animated.

    First Sim Frame now really freezes those inputs, so a file saved before the
    fix is switched once to Every Sim Frame, which is what it did in practice.
    Mesh sources always froze and keep their mode; new sources keep theirs.
    """
    sources = _sources_module(monkeypatch)
    points = _source_group("SOURCE", source_region_kind="POINTS")
    volume = _source_group("SOURCE", source_region_kind="VOLUME_GRID")
    volume_sink = _source_group("SINK", sink_region_kind="VOLUME_GRID")
    field = _source_group("FIELD", source_ui_schema_version=0)
    legacy_field = _source_group(
        "SOURCE", source_ui_schema_version=2, source_mode="FIELD",
        source_sampling_mode="INHERIT")
    mesh = _source_group("SOURCE", source_region_kind="MESH_SOLID")
    every = _source_group("SOURCE", source_region_kind="POINTS",
                          mesh_evaluation_mode="EVERY_SIM_FRAME")
    new = _source_group("SOURCE", source_region_kind="POINTS",
                        source_ui_schema_version=sources.CURRENT_SOURCE_UI_SCHEMA)
    untagged = _source_group("NONE", source_region_kind="POINTS")
    scene = SimpleNamespace(objects=[
        points, volume, volume_sink, field, legacy_field, mesh, every, new,
        untagged])

    assert sources.migrate_source_schema(scene) == 5

    for obj in (points, volume, volume_sink, field, legacy_field, every):
        assert obj.fluidsim.mesh_evaluation_mode == "EVERY_SIM_FRAME"
    assert mesh.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"
    assert new.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"
    assert untagged.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"
    for obj in (points, volume, volume_sink, field, legacy_field, mesh, every, new):
        assert obj.fluidsim.source_ui_schema_version == sources.CURRENT_SOURCE_UI_SCHEMA
    assert untagged.fluidsim.source_ui_schema_version == 4
    # The legacy field still went through the sampling migration first.
    assert legacy_field.fluidsim.source_sampling_mode == "LEGACY_ABSOLUTE"

    # Stamped: a user's later choice of First Sim Frame survives reloads.
    points.fluidsim.mesh_evaluation_mode = "FIRST_SIM_FRAME"
    assert sources.migrate_source_schema(scene) == 0
    assert points.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"


def test_cadence_migration_preserves_pre_region_schema_semantics(monkeypatch):
    """Below schema 3 the runtime ignored region kinds; stamping must not revive them."""
    sources = _sources_module(monkeypatch)
    sink = _source_group("SINK", source_ui_schema_version=2,
                         sink_region_kind="VOLUME_GRID")
    mesh_sink = _source_group("SINK", source_ui_schema_version=0,
                              sink_region_kind="ANALYTIC", geometry_mode="MESH",
                              sink_region_mode="SURFACE")
    scene = SimpleNamespace(objects=[sink, mesh_sink])

    assert sources.migrate_source_schema(scene) == 0
    assert sink.fluidsim.sink_region_kind == "ANALYTIC"
    assert mesh_sink.fluidsim.sink_region_kind == "MESH_SHELL"
    for obj in (sink, mesh_sink):
        assert obj.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"
        assert obj.fluidsim.source_ui_schema_version == sources.CURRENT_SOURCE_UI_SCHEMA


def test_source_schema_migration_runs_on_file_load(monkeypatch):
    sources = _sources_module(monkeypatch)
    points = _source_group("SOURCE", source_region_kind="POINTS")
    monkeypatch.setattr(sources.bpy, "data", SimpleNamespace(objects=[points]),
                        raising=False)

    sources._on_load_post(None)

    assert points.fluidsim.mesh_evaluation_mode == "EVERY_SIM_FRAME"
    assert points.fluidsim.source_ui_schema_version == sources.CURRENT_SOURCE_UI_SCHEMA


@pytest.mark.parametrize("tag", ["tag_source", "tag_sink", "tag_field"])
def test_newly_tagged_inputs_are_stamped_current(monkeypatch, tag):
    sources = _sources_module(monkeypatch)
    obj = _source_group("NONE", source_ui_schema_version=0)
    getattr(sources, tag)(obj)
    assert obj.fluidsim.source_ui_schema_version == sources.CURRENT_SOURCE_UI_SCHEMA
    assert obj.fluidsim.mesh_evaluation_mode == "FIRST_SIM_FRAME"


class _RecordingGroup(SimpleNamespace):
    """An object group that records whether callbacks were suppressed per write."""

    def __setattr__(self, name, value):
        import importlib

        writes = self.__dict__.setdefault("_writes", [])
        scene = self.__dict__.get("_scene")
        if scene is not None:
            pending = importlib.import_module(
                "fluidSim_warp_blender51.blender.pending_settings")
            writes.append((name, pending._interaction_state(scene).suppress_callbacks))
        super().__setattr__(name, value)


def test_sampling_migration_is_not_an_edit_and_skips_linked_sources(monkeypatch):
    """The sampling step restores saved behaviour, like the step after it.

    It wrote ``source_sampling_mode`` and ``source_sampling_multiplier`` with
    their Reset callbacks live, so opening an old file with a running session
    could flag a pending Reset, and it wrote into linked-library objects, whose
    data is read-only and owned by the library file.
    """
    sources = _sources_module(monkeypatch)
    local = _source_group("SOURCE", source_ui_schema_version=3,
                          source_sampling_mode="INHERIT",
                          source_sampling_multiplier=2.0)
    linked = _source_group("SOURCE", source_ui_schema_version=3,
                           source_sampling_mode="INHERIT",
                           source_sampling_multiplier=2.0)
    linked.library = SimpleNamespace(name="lib.blend")
    scene = SimpleNamespace(name="Scene", objects=[local, linked])
    local.fluidsim = _RecordingGroup(**vars(local.fluidsim))
    local.fluidsim._scene = scene

    assert sources.migrate_source_sampling_schema(scene) == 1

    assert local.fluidsim.source_sampling_mode == "LEGACY_ABSOLUTE"
    assert local.fluidsim.source_sampling_multiplier == 1.0
    assert local.fluidsim.source_ui_schema_version == 4
    sampling_writes = [(name, suppressed) for name, suppressed in local.fluidsim._writes
                       if name.startswith("source_")]
    assert sampling_writes and all(suppressed for _name, suppressed in sampling_writes)
    assert linked.fluidsim.source_sampling_mode == "INHERIT"
    assert linked.fluidsim.source_sampling_multiplier == 2.0
    assert linked.fluidsim.source_ui_schema_version == 3


def test_sampling_migration_keeps_a_pre_region_schema_mesh_source_a_mesh(monkeypatch):
    """Lifting a liquid source past schema 3 must pin its legacy region kinds.

    Below schema 3 the runtime simulates ``geometry_mode = 'MESH'`` as a
    MESH_SHELL source (``legacy_region_kinds``). The sampling step lifted such
    a source straight to schema 4, so the native step after it no longer saw
    it as pre-region and the unread default ANALYTIC kind took over: an old
    mesh source opened as an analytic box.
    """
    sources = _sources_module(monkeypatch)
    mesh = _source_group("SOURCE", source_ui_schema_version=0,
                         source_region_kind="ANALYTIC", geometry_mode="MESH")
    analytic = _source_group("SOURCE", source_ui_schema_version=2,
                             source_region_kind="POINTS", geometry_mode="ANALYTIC")
    scene = SimpleNamespace(name="Scene", objects=[mesh, analytic])
    simulated = [sources.legacy_region_kinds(obj.fluidsim)[0] for obj in (mesh, analytic)]

    sources.migrate_source_schema(scene)

    assert simulated == ["MESH_SHELL", "ANALYTIC"]
    assert [obj.fluidsim.source_region_kind for obj in (mesh, analytic)] == simulated
    for obj in (mesh, analytic):
        assert obj.fluidsim.source_ui_schema_version == sources.CURRENT_SOURCE_UI_SCHEMA


def test_enabling_the_addon_migrates_the_open_files_particle_colour_mode(monkeypatch):
    """Load-time migrations also run for the file open when the add-on is enabled.

    ``register_handlers`` ran the domain-resolution step for the already-open
    file but not the removed Time Offset colour step, so a file opened before
    enabling FluidSim kept the unreadable colour mode until it was reloaded.
    """
    file_compat = _file_compat(monkeypatch)
    from fluidSim_warp_blender51.properties import PARTICLE_ATTR_ITEMS

    stale, stale_seen = _particle_mode_scene(len(PARTICLE_ATTR_ITEMS))
    monkeypatch.setattr(file_compat, "bpy", SimpleNamespace(
        app=SimpleNamespace(handlers=SimpleNamespace(load_post=[])),
        data=SimpleNamespace(objects=[], scenes=[stale])))

    file_compat.register_handlers()
    try:
        assert stale_seen == {"particle_attribute_mode": "NONE"}
    finally:
        file_compat.unregister_handlers()


def test_scenes_never_saved_with_fluidsim_are_told_apart(monkeypatch):
    """Quality tiers write real values on new scenes; older saved scenes keep the
    legacy multiplier until a tier is chosen (review finding on PR #109)."""
    file_compat = _file_compat(monkeypatch)
    key = file_compat.SCENE_SCHEMA_KEY
    assert file_compat.scene_saved_by_fluidsim(_scene({key: 4})) is True
    assert file_compat.scene_saved_by_fluidsim(_scene({key: 1, "live": True})) is True
    assert file_compat.scene_saved_by_fluidsim(_scene({"live": True})) is False
    assert file_compat.scene_saved_by_fluidsim(_scene(None)) is False
    assert file_compat.scene_saved_by_fluidsim(SimpleNamespace(name="stand-in")) is None


class _IDScene(dict):
    """A scene with ID properties and a stored FluidSim group."""

    def __init__(self, stored, objects=()):
        super().__init__()
        self.name = "Scene"
        self.library = None
        self.objects = list(objects)
        self.bl_system_properties_get = lambda: None if stored is None else {"fluidsim": stored}


def test_a_scene_saved_by_3_x_keeps_the_old_quality_model_on_open(monkeypatch):
    """1.1-3.x wrote no scene stamp; their scenes must not be taken for new ones
    (review finding on PR #109)."""
    file_compat = _file_compat(monkeypatch)
    quality_tiers = _reload_module("fluidSim_warp_blender51.blender.quality_tiers")

    old = _IDScene({"quality": 1, "live": 0})  # saved by 3.2
    old_domain_only = _IDScene(None, objects=[SimpleNamespace(
        bl_system_properties_get=lambda: {"fluidsim_domain": {"resolution_divisions": 96}})])
    fresh = _IDScene(None)  # a file never used with FluidSim
    stamped = _IDScene({file_compat.SCENE_SCHEMA_KEY: 4, "quality": 1})
    assert quality_tiers.is_explicit(old)  # before the open check, it looks new

    quality_tiers.mark_loaded_scenes([old, old_domain_only, fresh, stamped])

    assert old[quality_tiers.QUALITY_MODEL_KEY] == quality_tiers.LEGACY_QUALITY_MODEL
    assert not quality_tiers.is_explicit(old)
    assert not quality_tiers.is_explicit(old_domain_only)
    assert quality_tiers.QUALITY_MODEL_KEY not in fresh and quality_tiers.is_explicit(fresh)
    assert quality_tiers.QUALITY_MODEL_KEY not in stamped and not quality_tiers.is_explicit(stamped)

    # Saving keeps the old scene on the old model; a tier choice still upgrades it.
    quality_tiers.stamp_new_scenes([old])
    assert not quality_tiers.is_explicit(old)
    quality_tiers.stamp_explicit(old)
    assert quality_tiers.is_explicit(old)


def test_open_and_append_check_old_scenes_first(monkeypatch):
    import inspect

    file_compat = _file_compat(monkeypatch)
    load = inspect.getsource(file_compat._on_load_post)
    assert load.index("_mark_legacy_quality") < load.index("migrate_domain_resolution")
    assert "_mark_legacy_quality(imported_scenes)" in inspect.getsource(
        file_compat._on_blend_import_post)


def test_enable_while_data_is_restricted_checks_the_open_file_later(monkeypatch):
    """CodeRabbit finding on PR #109: if the open file cannot be read while the
    add-on registers, its old scenes are still marked once it can."""
    file_compat = _file_compat(monkeypatch)
    registered = []
    timers = SimpleNamespace(is_registered=lambda fn: fn in registered,
                             register=lambda fn, first_interval=0.0: registered.append(fn))
    monkeypatch.setattr(file_compat.bpy, "app", SimpleNamespace(
        handlers=getattr(getattr(file_compat.bpy, "app", None), "handlers", None),
        timers=timers), raising=False)
    file_compat._retry_open_file_quality_check()
    file_compat._retry_open_file_quality_check()
    assert registered == [file_compat._mark_open_file_quality]

    marked = []
    monkeypatch.setattr(file_compat, "_mark_legacy_quality", marked.append)
    monkeypatch.setattr(file_compat.bpy, "data", SimpleNamespace(
        filepath="/tmp/old.blend", scenes=("old scene",)), raising=False)
    assert file_compat._mark_open_file_quality() is None
    assert marked == [("old scene",)]


def test_enable_with_restricted_data_schedules_the_open_file_check(monkeypatch):
    """CodeRabbit finding on PR #109: Blender's restricted ``bpy.data`` has no
    attributes at all, so a defaulted read must not be taken for "no file"."""
    file_compat = _file_compat(monkeypatch)
    scheduled = []
    monkeypatch.setattr(file_compat, "_retry_open_file_quality_check",
                        lambda: scheduled.append(True))
    marked = []
    monkeypatch.setattr(file_compat, "_mark_legacy_quality", marked.append)

    class _RestrictData:  # like bpy_restrict_state._RestrictData
        pass

    monkeypatch.setattr(file_compat.bpy, "data", _RestrictData(), raising=False)
    for name in ("migrate_domain_resolution", "migrate_domain_preconditioner",
                 "migrate_removed_particle_color_mode"):
        monkeypatch.setattr(file_compat, name, lambda: None)
    file_compat.register_handlers()
    file_compat.unregister_handlers()
    assert scheduled == [True]
    assert marked == []
