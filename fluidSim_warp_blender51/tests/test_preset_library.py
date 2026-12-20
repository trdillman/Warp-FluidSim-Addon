from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from fluidsim_testpkg.presets import library
from fluidsim_testpkg.presets.schema import PresetV1


def _user_preset(identifier="my_water"):
    return PresetV1.from_dict({
        "schema_version": 1,
        "id": identifier,
        "name": "My Water",
        "description": "User preset",
        "expected_scale": "metres",
        "performance_cost": "Medium",
        "requires_reset": True,
        "settings": {"voxel_size": 0.08, "flip_ratio": 0.9},
        "source_version": "1.0.249",
    })


def test_all_builtins_validate_and_have_unique_ids():
    records = library.built_in_presets()
    assert {record.preset.id for record in records} == {
        "preview_water", "production_water", "splash_whitewater",
        "honey", "thick_liquid", "thin_liquid",
        "water_surface_tension", "stylized_high_tension",
    }
    assert len(records) == len({record.preset.id for record in records})


def test_pre_phase5_presets_explicitly_disable_surface_tension():
    records = {record.preset.id: record.preset for record in library.built_in_presets()}
    for identifier in (
        "preview_water", "production_water", "splash_whitewater",
        "honey", "thick_liquid", "thin_liquid",
    ):
        assert records[identifier].settings["surface_tension_enabled"] is False


def test_user_preset_atomic_save_and_load(tmp_path: Path):
    path = library.save_user_preset(_user_preset(), tmp_path)
    assert path == tmp_path / "my_water.json"
    assert library.load_preset("USER:my_water", tmp_path) == _user_preset()
    assert list(tmp_path.glob("*.tmp")) == []
    with pytest.raises(FileExistsError):
        library.save_user_preset(_user_preset(), tmp_path)


def test_user_cannot_override_builtin(tmp_path: Path):
    with pytest.raises(ValueError, match="built-in"):
        library.save_user_preset(_user_preset("preview_water"), tmp_path)


def test_one_invalid_user_preset_does_not_hide_the_healthy_ones(tmp_path: Path):
    """B61: a malformed file is skipped with a diagnostic, not fatal to all."""
    library.save_user_preset(_user_preset(), tmp_path)
    library.save_user_preset(_user_preset("other_water"), tmp_path)
    (tmp_path / "broken.json").write_text(
        '{"schema_version": 1, "id": "broken"}',
        encoding="utf-8",
    )
    (tmp_path / "garbage.json").write_text("{not json", encoding="utf-8")
    duplicate = _user_preset("my_water").to_dict()
    (tmp_path / "z_duplicate.json").write_text(
        __import__("json").dumps(duplicate), encoding="utf-8")

    records = library.discover_presets(tmp_path)

    users = [record.preset.id for record in records if record.source == "USER"]
    assert users == ["my_water", "other_water"]
    diagnostics = library.preset_diagnostics()
    assert len(diagnostics) == 3
    assert any("broken.json" in item for item in diagnostics)
    assert any("garbage.json" in item for item in diagnostics)
    assert any("z_duplicate.json" in item and "duplicate" in item
               for item in diagnostics)
    assert library.load_preset("USER:my_water", tmp_path) == _user_preset()
    # Loading the broken preset by name still explains why it cannot load.
    with pytest.raises(ValueError, match="broken.json"):
        library.load_preset("USER:broken", tmp_path)


def test_cached_discovery_matches_a_fresh_scan_through_every_folder_change(
        tmp_path: Path, monkeypatch):
    """P16: discovery is cached, but never stale against the files on disk."""
    reads = []
    real_read = library._read
    monkeypatch.setattr(library, "_read", lambda path: reads.append(path.name) or real_read(path))

    def fresh():
        library.invalidate_preset_cache()
        records = library.discover_presets(tmp_path)
        return records, library.preset_diagnostics()

    def cached():
        return library.discover_presets(tmp_path), library.preset_diagnostics()

    library.invalidate_preset_cache()
    first = cached()
    reads.clear()
    assert cached() == first
    assert reads == []  # an unchanged folder is not re-read

    def check():
        got = cached()
        assert got == fresh()
        return got

    path = library.save_user_preset(_user_preset(), tmp_path)  # add
    assert [r.preset.id for r in check()[0] if r.source == "USER"] == ["my_water"]
    edited = _user_preset().to_dict()
    edited["settings"]["flip_ratio"] = 0.5
    before = path.stat().st_mtime_ns
    path.write_text(__import__("json").dumps(edited), encoding="utf-8")  # rewrite
    # A same-size hand edit lands seconds later; make that explicit rather
    # than rely on the file-time tick between two writes in this test.
    __import__("os").utime(path, ns=(before + 2_000_000_000,) * 2)
    users = [r for r in check()[0] if r.source == "USER"]
    assert users[0].preset.settings["flip_ratio"] == 0.5
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")  # bad file
    assert len(check()[1]) == 1
    (tmp_path / "broken.json").unlink()  # delete
    path.unlink()
    assert check() == first


@pytest.mark.parametrize("error", [ImportError("no bpy"), RuntimeError("no profile")])
def test_discovery_tolerates_only_unavailable_user_profile(monkeypatch, error):
    monkeypatch.setattr(library, "user_presets", lambda _directory=None: (_ for _ in ()).throw(error))

    assert library.discover_presets() == library.built_in_presets()


def test_user_preset_dir_supports_legacy_addon_loading(monkeypatch, tmp_path):
    utils = SimpleNamespace(
        user_resource=lambda resource_type: str(tmp_path),
        extension_path_user=lambda *args, **kwargs: pytest.fail(
            "legacy add-on must not use the extension-only storage API"
        ),
    )
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace(utils=utils))

    directory = library.user_preset_dir(create=True)

    assert directory == tmp_path / "fluidsim_testpkg" / "presets"
    assert directory.is_dir()


def test_user_preset_dir_uses_extension_namespace_when_available(
        monkeypatch, tmp_path):
    calls = []
    utils = SimpleNamespace(
        extension_path_user=lambda package, **kwargs: (
            calls.append((package, kwargs)) or str(tmp_path)
        ),
    )
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace(utils=utils))
    monkeypatch.setattr(
        library, "__package__", "bl_ext.user_default.fluidsim.presets"
    )

    assert library.user_preset_dir(create=True) == tmp_path
    assert calls == [
        ("bl_ext.user_default.fluidsim", {"path": "presets", "create": True})
    ]


def test_apply_preset_writes_values_to_explicit_target():
    """Post-migration the operator passes the domain-object settings as target;
    preset values must land there, never on the stale scene.fluidsim ghost."""
    class Group:
        def __init__(self):
            self.voxel_size = 0.05
            self.flip_ratio = 0.97
            self.active_preset_id = ""

    stale = Group()
    domain = Group()
    scene = SimpleNamespace(fluidsim=stale)

    result = library.apply_preset(scene, _user_preset(), target=domain)

    # Solver values go to the explicit target (the live domain settings)...
    assert domain.voxel_size == 0.08
    assert domain.flip_ratio == 0.9
    # ...and never touch the stale scene-level group.
    assert stale.voxel_size == 0.05
    assert stale.flip_ratio == 0.97
    # "Applied:" feedback is read from the scene-level group by the panel, so
    # active_preset_id is written there, not on the value target.
    assert stale.active_preset_id == "my_water"
    assert domain.active_preset_id == ""
    assert result.requires_reset is True
    assert set(result.changed) == {"voxel_size", "flip_ratio"}


def test_apply_preset_routes_fields_through_field_target():
    """Scene-owned fields (e.g. whitewater_output_mode) must land on the scene
    group even when solver fields are routed to the migrated domain object —
    the split-brain bug where a single ``target`` silently no-ops the
    scene-owned side of a preset."""
    class Group:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    scene_fs = Group(voxel_size=0.05, whitewater_output_mode="COMBINED", active_preset_id="")
    domain_fs = Group(voxel_size=0.05, whitewater_output_mode="COMBINED", active_preset_id="")
    scene = SimpleNamespace(fluidsim=scene_fs)

    preset = PresetV1.from_dict({
        "schema_version": 1,
        "id": "splash_whitewater",
        "name": "Splash + Whitewater",
        "description": "Splash and whitewater preset",
        "expected_scale": "metres",
        "performance_cost": "Medium",
        "requires_reset": True,
        "settings": {"voxel_size": 0.08, "whitewater_output_mode": "SEPARATE"},
        "source_version": "1.0.249",
    })

    def field_target(key):
        return scene_fs if key == "whitewater_output_mode" else domain_fs

    result = library.apply_preset(
        scene, preset, target=domain_fs, field_target=field_target
    )

    assert domain_fs.voxel_size == 0.08
    assert scene_fs.whitewater_output_mode == "SEPARATE"
    # The solver-only field must never leak onto the scene-owned group, and
    # vice versa.
    assert scene_fs.voxel_size == 0.05
    assert domain_fs.whitewater_output_mode == "COMBINED"
    assert set(result.changed) == {"voxel_size", "whitewater_output_mode"}


def test_capture_scene_preset_routes_fields_through_field_source():
    """Save-as-preset must read each field from its actual owner, not just the
    domain settings passed as ``source`` — otherwise a scene-owned field like
    ``whitewater_output_mode`` is captured from the stale/default domain copy."""
    valid = {key: _spec_valid_value(spec) for key, spec in library.SETTING_SPECS.items()}
    scene_fs = SimpleNamespace(
        **{**valid, "flip_ratio": 0.97, "whitewater_output_mode": "SEPARATE"})
    domain_fs = SimpleNamespace(
        **{**valid, "flip_ratio": 0.9, "whitewater_output_mode": "COMBINED"})
    scene = SimpleNamespace(fluidsim=scene_fs)

    def field_source(key):
        return scene_fs if key == "whitewater_output_mode" else domain_fs

    preset = library.capture_scene_preset(
        scene,
        identifier="mixed",
        name="Mixed",
        description="Captured through per-field ownership",
        expected_scale="metres",
        performance_cost="Medium",
        source=domain_fs,
        field_source=field_source,
    )

    assert preset.settings["flip_ratio"] == 0.9
    assert preset.settings["whitewater_output_mode"] == "SEPARATE"


def _spec_valid_value(spec):
    """A value inside ``spec``'s allowed domain, for building complete groups."""
    if spec.value_type is bool:
        return False
    if spec.choices:
        return spec.choices[0]
    if spec.value_type is str:
        return ""
    base = spec.minimum if spec.minimum is not None else 1
    return spec.value_type(base)


def test_capture_scene_preset_snapshots_explicit_source():
    """Save-as-preset must snapshot the live domain settings, not the ghost."""
    valid = {key: _spec_valid_value(spec) for key, spec in library.SETTING_SPECS.items()}
    stale = SimpleNamespace(**{**valid, "cfl": 1.0, "flip_ratio": 0.97})
    domain = SimpleNamespace(**{**valid, "cfl": 2.5, "flip_ratio": 0.9})
    scene = SimpleNamespace(fluidsim=stale)

    preset = library.capture_scene_preset(
        scene,
        identifier="from_domain",
        name="From Domain",
        description="Captured from the live domain settings",
        expected_scale="metres",
        performance_cost="Medium",
        source=domain,
    )

    assert preset.settings["cfl"] == 2.5
    assert preset.settings["flip_ratio"] == 0.9


def test_captured_liquid_leaves_resolution_and_bake_settings_to_quality():
    """A saved liquid is how it behaves, not how fine it is: Quality owns that."""
    valid = {key: _spec_valid_value(spec) for key, spec in library.SETTING_SPECS.items()}
    valid.update(resolution_divisions=300, voxel_size=4.0 / 300)
    domain = SimpleNamespace(**valid)
    preset = library.capture_scene_preset(
        SimpleNamespace(fluidsim=domain),
        identifier="no_tier", name="No Tier", description="Behaviour only",
        expected_scale="Any scale", performance_cost="Low", source=domain,
    )
    assert library.LIQUID_EXCLUDED_SETTINGS.isdisjoint(preset.settings)
    assert "flip_ratio" in preset.settings


@pytest.mark.parametrize("overrides", [
    # The splat radius property stores up to 16.
    {"surface_splat_radius": 12},
    {"cfl": 4.0},
])
def test_save_preset_accepts_values_the_ui_can_store(tmp_path: Path, overrides):
    """B56: Save Preset must not reject settings the properties can hold."""
    valid = {key: _spec_valid_value(spec) for key, spec in library.SETTING_SPECS.items()}
    valid.update(resolution_divisions=64, voxel_size=4.0 / 64, surface_splat_radius=2)
    valid.update(overrides)
    domain = SimpleNamespace(**valid)

    preset = library.capture_scene_preset(
        SimpleNamespace(fluidsim=domain),
        identifier="fine_grid",
        name="Fine Grid",
        description="Captured from a UI-valid scene",
        expected_scale="metres",
        performance_cost="High",
        source=domain,
    )
    library.save_user_preset(preset, tmp_path)

    loaded = library.load_preset("USER:fine_grid", tmp_path)
    for key, value in overrides.items():
        assert loaded.settings[key] == pytest.approx(value)


def test_apply_preset_rolls_back_on_assignment_failure():
    class Target:
        voxel_size = 0.05
        flip_ratio = 0.97
        active_preset_id = ""

        def __setattr__(self, name, value):
            if name == "flip_ratio" and value == 0.9:
                raise RuntimeError("synthetic RNA failure")
            object.__setattr__(self, name, value)

    target = Target()
    scene = SimpleNamespace(fluidsim=target)
    with pytest.raises(RuntimeError, match="synthetic"):
        library.apply_preset(scene, _user_preset())
    assert target.voxel_size == 0.05
    assert target.flip_ratio == 0.97
