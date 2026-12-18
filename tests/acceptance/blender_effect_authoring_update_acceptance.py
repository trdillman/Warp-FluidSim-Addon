"""Foreground acceptance of the installed candidate extension.

The caller owns profile isolation, process deadlines, and GPU allocation. This
script never enables the source checkout or saves user preferences. It checks
authoring RNA/operators and two live particle-preview frames with authoring off.
Expected add-on and Warp versions come from the candidate's ``version.py``,
after each package's ``blender_manifest.toml`` is checked against
``VERSION_STRING``. ``FLUIDSIM_EXPECTED_VERSION`` and
``FLUIDSIM_EXPECTED_WARP_VERSION`` override those expectations when set.
"""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
from datetime import datetime, timezone

import bpy


# Load only the pytest-free device helper, never put the source add-on on sys.path.
_device_spec = importlib.util.spec_from_file_location(
    "_authoring_test_device", Path(__file__).resolve().parents[1] / "support" / "_test_device.py"
)
_device_helper = importlib.util.module_from_spec(_device_spec)
_device_spec.loader.exec_module(_device_helper)
script_device = _device_helper.script_device

# Source package for this candidate. Read as files only; never imported as an add-on.
CANDIDATE_PACKAGE = Path(__file__).resolve().parents[2] / "fluidSim_warp_blender51"
EXPECTED_VERSION_ENV = "FLUIDSIM_EXPECTED_VERSION"
EXPECTED_WARP_VERSION_ENV = "FLUIDSIM_EXPECTED_WARP_VERSION"


def _env_override(environ, name):
    value = environ.get(name)
    if value is None:
        return ""
    return str(value).strip()


def _release_identity(package_root):
    """``VERSION_STRING`` and ``CERTIFIED_WARP_VERSION`` for one package root.

    ``blender_manifest.toml`` must declare the same version as ``VERSION_STRING``.
    The package is not placed on ``sys.path``.
    """
    root = Path(package_root)
    version_path = root / "version.py"
    # A fresh module name per root so two packages loaded in one process stay distinct.
    module_name = "_candidate_release_identity_" + hashlib.sha256(
        str(version_path.resolve()).encode()
    ).hexdigest()[:16]
    spec = importlib.util.spec_from_file_location(module_name, version_path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load release identity from {version_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    version = module.VERSION_STRING
    warp = module.CERTIFIED_WARP_VERSION
    if not isinstance(version, str) or not version:
        raise AssertionError(f"VERSION_STRING in {version_path} must be a non-empty string")
    if not isinstance(warp, str) or not warp:
        raise AssertionError(f"CERTIFIED_WARP_VERSION in {version_path} must be a non-empty string")
    manifest_path = root / "blender_manifest.toml"
    manifest_version = tomllib.loads(manifest_path.read_text(encoding="utf-8"))["version"]
    if manifest_version != version:
        raise AssertionError(
            f"{manifest_path} version {manifest_version!r} does not match VERSION_STRING {version!r}"
        )
    return {"VERSION_STRING": version, "CERTIFIED_WARP_VERSION": warp}


def expected_release_versions(install_root, candidate_root=CANDIDATE_PACKAGE, environ=None):
    """Expected add-on version and certified Warp version for an installed candidate.

    Both roots must be internally consistent. The installed version must equal
    ``FLUIDSIM_EXPECTED_VERSION`` when that override is set, otherwise the
    candidate ``VERSION_STRING``. Warp is ``FLUIDSIM_EXPECTED_WARP_VERSION`` when
    set, otherwise the candidate ``CERTIFIED_WARP_VERSION``.
    """
    if environ is None:
        environ = os.environ
    candidate = _release_identity(candidate_root)
    if Path(install_root).resolve() == Path(candidate_root).resolve():
        installed = candidate
    else:
        installed = _release_identity(install_root)
    expected_version = _env_override(environ, EXPECTED_VERSION_ENV) or candidate["VERSION_STRING"]
    expected_warp = _env_override(environ, EXPECTED_WARP_VERSION_ENV) or candidate["CERTIFIED_WARP_VERSION"]
    if installed["VERSION_STRING"] != expected_version:
        raise AssertionError(
            f"installed {install_root} version {installed['VERSION_STRING']!r} "
            f"does not match expected {expected_version!r}"
        )
    return expected_version, expected_warp


AUTHORING_ACTIONS = (
    "effect_create_custom", "effect_convert_to_custom", "effect_parameter_add",
    "effect_parameter_remove", "effect_parameter_move", "effect_kernel_add",
    "effect_kernel_remove", "effect_field_add", "effect_field_remove",
    "effect_generate_boilerplate", "effect_session_trust", "effect_test_sandbox", "effect_validate_kernel",
    "effect_install_to_library", "open_effect_authoring_workspace",
)


def check_playback_with_authoring_off(package_name, prefs, device, report):
    """Use the normal setup/live/frame-handler path, bounded to two frames."""
    import numpy as np

    bridge = importlib.import_module(package_name + ".blender.scene_bridge")
    assert not prefs.enable_effect_authoring
    assert bpy.context.window is not None, "This acceptance requires foreground Blender"
    # A separate owned scene keeps intentionally invalid authoring drafts out of admission.
    scene = bpy.data.scenes.new("Authoring Disabled Playback Acceptance")
    bpy.context.window.scene = scene
    bpy.ops.mesh.primitive_cube_add(size=0.5, location=(0.0, 0.0, 1.0))
    source = bpy.context.object
    assert bpy.ops.fluidsim.setup_scene(mode="QUICK_LIQUID", start_preview=False) == {"FINISHED"}
    domain = bridge.active_domain_settings(scene)
    assert domain is not None
    domain.voxel_size = 0.1
    domain.max_particles = 120_000
    domain.gravity = (0.0, 0.0, -9.81)
    domain.surface_enabled = False
    domain.whitewater_enabled = False
    source.fluidsim.source_mode = "PARTICLES"
    source.fluidsim.shape = "BOX"
    source.fluidsim.emission_mode = "INITIAL_FILL"
    source.fluidsim.initial_velocity = (0.0, 0.0, 0.0)
    fs = scene.fluidsim
    fs.liquid_view_mode = "PARTICLES"
    fs.particle_display_fraction = 1.0
    prefs.device = str(device)
    scene.frame_set(scene.frame_start)
    sess = bridge.session()
    samples = []
    positions = []
    try:
        fs.live = True  # Real preference/property callback initializes the live session.
        assert sess.active, fs.status
        assert str(sess.solver.device) == str(device)
        for offset in (1, 2):
            scene.frame_set(scene.frame_start + offset)  # Real frame handlers, not direct solver.step.
            assert not prefs.enable_effect_authoring
            assert fs.live and sess.active, fs.status
            count = int(sess.solver.particles.refresh_host_count())
            assert count > 0, "Live setup emitted no particles"
            position = sess.solver.particles.position[:count].numpy().copy()
            assert np.isfinite(position).all()
            positions.append(position)
            samples.append({"timeline_frame": scene.frame_current,
                            "solver_frame": int(sess.solver.frame), "particle_count": count,
                            "positions_sha256": hashlib.sha256(position.tobytes()).hexdigest()})
        assert samples[1]["solver_frame"] > samples[0]["solver_frame"]
        assert not np.array_equal(positions[0], positions[1]), "Particle state did not advance"
        assert fs.stat_particles > 0 and fs.stat_voxels > 0
        particles = scene.objects.get("FluidSim Particles")
        assert particles is not None, "Live preview did not publish its particle object"
        report["simulation_playback_tested"] = True
        report["authoring_disabled_playback"] = {
            "path": "Guided Quick Liquid -> Live property -> frame_set handlers",
            "samples": samples, "preference_remained_disabled": True,
            "voxel_size": float(domain.voxel_size), "max_particles": int(domain.max_particles),
            "view": "PARTICLES", "performance_qualified": False,
        }
    finally:
        fs.live = False
        if bpy.ops.fluidsim.release.poll():
            assert bpy.ops.fluidsim.release() == {"FINISHED"}


def main(report):
    package_name = "bl_ext.fluidsim_ci.fluidsim_warp"
    package = sys.modules.get(package_name)
    assert package is not None, "The installed extension must already be enabled"
    install_root = Path(os.environ["FLUIDSIM_EXPECTED_INSTALL_ROOT"]).resolve()
    loaded_root = Path(package.__file__).resolve().parent
    assert loaded_root.is_relative_to(install_root), (loaded_root, install_root)
    version, expected_warp = expected_release_versions(loaded_root, CANDIDATE_PACKAGE)
    expected_head = os.environ["FLUIDSIM_EXPECTED_SOURCE_HEAD"]
    assert len(expected_head) == 40 and all(c in "0123456789abcdef" for c in expected_head)
    effects = importlib.import_module(package_name + ".blender.effects")
    workspace = importlib.import_module(package_name + ".blender.effect_workspace")
    effect_ui = importlib.import_module(package_name + ".blender.effect_ui")
    import warp as wp

    assert wp.__version__ == expected_warp, wp.__version__
    device = wp.get_device(script_device())
    assert device.is_cuda
    report.update(
        expected_source_head=expected_head,
        loaded_package=str(loaded_root), version=version,
        blender_version=bpy.app.version_string, warp_version=wp.__version__,
        device=str(device), device_name=device.name,
        loaded_source_hashes={
            str(Path(module.__file__).resolve().relative_to(loaded_root)):
            hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
            for module in (effects, workspace)
        },
    )
    prefs = bpy.context.preferences.addons[package_name].preferences
    prefs.enable_effect_authoring = False
    assert effect_ui.FLUIDSIM_PT_custom_effects.poll(bpy.context)
    assert bpy.ops.fluidsim.effect_add(effect_id="fluidsim.vortex_force") == {"FINISHED"}
    before = len(bpy.context.scene.fluidsim_effects.items)
    for name in AUTHORING_ACTIONS:
        op = getattr(bpy.ops.fluidsim, name)
        assert not op.poll(), name
        try:
            op("EXEC_DEFAULT")
        except RuntimeError:
            pass  # Blender rejects dispatch at poll before any operator work.
        else:
            raise AssertionError(f"Disabled authoring dispatched {name}")
    assert len(bpy.context.scene.fluidsim_effects.items) == before
    report["disabled_authoring_dispatch"] = list(AUTHORING_ACTIONS)
    report["artist_effect_add_with_authoring_off"] = True

    prefs.enable_effect_authoring = True
    assert all(getattr(bpy.ops.fluidsim, name).poll() for name in AUTHORING_ACTIONS)
    assert bpy.ops.fluidsim.effect_create_custom(template="PARTICLE_FORCE",
                                               effect_name="Authoring Update Acceptance") == {"FINISHED"}
    scene = bpy.context.scene
    item = scene.fluidsim_effects.items[scene.fluidsim_effects.active_index]
    param = next(p for p in item.parameters if p.key == "strength")
    kernel = item.kernels[0]
    saved_json = item.definition_json
    saved_csv, saved_text = kernel.parameter_keys_csv, kernel.source_text
    saved_source = saved_text.as_string()
    saved_text_name = saved_text.name
    instance_id = item.instance_id
    private_temp = Path(os.environ["TEMP"])
    assert private_temp.is_absolute(), "Caller must provide an absolute private TEMP root"
    roundtrip_dir = Path(tempfile.mkdtemp(prefix="effect-authoring-roundtrip-", dir=private_temp))

    def save_reopen(label):
        nonlocal scene, item, param, kernel
        blend_path = roundtrip_dir / f"{label}.blend"
        assert bpy.ops.wm.save_as_mainfile("EXEC_DEFAULT", filepath=str(blend_path),
                                           check_existing=False) == {"FINISHED"}
        assert bpy.ops.wm.open_mainfile("EXEC_DEFAULT", filepath=str(blend_path),
                                       load_ui=False) == {"FINISHED"}
        # Every RNA handle from the previous Main database is now invalid.
        scene = bpy.context.scene
        item = next(p for p in scene.fluidsim_effects.items if p.instance_id == instance_id)
        param = next(p for p in item.parameters if p.key == "strength")
        kernel = item.kernels[0]
        assert param.get("key") == "strength", "Stored key was not preserved across reopen"
        assert item.definition_json == saved_json
        report.setdefault("blend_roundtrips", []).append({
            "path": str(blend_path),
            "sha256": hashlib.sha256(blend_path.read_bytes()).hexdigest(),
            "writer_version": version,
            "shape": label,
            "older_release_writer_verified": False,
        })

    def rejected_rename():
        try:
            param.key = "renamed_strength"
        except (ValueError, RuntimeError, TypeError):
            pass  # RNA versions differ in whether callback errors propagate.
        assert param.key == "strength", "Registered RNA allowed a referenced key rename"

    rejected_rename()
    assert kernel.parameter_keys_csv == saved_csv
    assert saved_text.as_string() == saved_source
    assert item.definition_json == saved_json
    save_reopen("current-template")
    assert kernel.parameter_keys_csv == saved_csv
    assert kernel.source_text.as_string() == saved_source
    rejected_rename()
    # An older .blend can have neither live binding CSV nor a live Text pointer.
    kernel.parameter_keys_csv = ""
    kernel.parameter_keys_authored = False
    kernel.source_text = None
    item.definition_json = saved_json
    rejected_rename()
    assert kernel.parameter_keys_csv == "" and kernel.source_text is None
    save_reopen("legacy-shaped-current-writer")
    assert kernel.parameter_keys_csv == "" and not kernel.parameter_keys_authored
    assert kernel.source_text is None
    baseline = effects.EffectDefinitionV2.from_dict(json.loads(saved_json)).kernels[0]
    restored = effects.kernel_definition_from_pg(kernel, baseline)
    assert restored.parameter_keys == baseline.parameter_keys
    assert restored.source.rstrip("\n") == baseline.source.rstrip("\n")
    rejected_rename()
    kernel.parameter_keys_csv = saved_csv
    kernel.parameter_keys_authored = True
    # The source Text may have had zero users in the legacy-shaped saved file.
    saved_text = bpy.data.texts.get(saved_text_name) or bpy.data.texts.new(saved_text_name)
    saved_text.clear()
    saved_text.write(saved_source)
    kernel.source_text = saved_text
    report["bound_rename_preserved_template_and_legacy"] = True

    for kind in ("FLOAT", "INT"):
        param.kind = kind
        param.has_minimum = param.has_maximum = False
        definition = effects.parameter_definition_from_pg(param)
        assert definition.minimum is None and definition.maximum is None
        param.minimum, param.maximum = -7.0, 13.0
        param.has_minimum = param.has_maximum = True
        definition = effects.parameter_definition_from_pg(param)
        assert (definition.minimum, definition.maximum) == (-7.0, 13.0)
        param.has_minimum = param.has_maximum = False
        definition = effects.parameter_definition_from_pg(param)
        assert definition.minimum is None and definition.maximum is None
    report["numeric_bounds_rna_roundtrip"] = ["FLOAT", "INT"]
    assert bpy.ops.fluidsim.effect_parameter_add() == {"FINISHED"}
    unused = item.parameters[-1]
    unused.key = "unreferenced_renamed"
    assert unused.key == "unreferenced_renamed"
    param.label = "Artist Friendly Strength"
    assert param.label == "Artist Friendly Strength" and param.key == "strength"
    report["unused_key_and_artist_label_edit"] = True
    prefs.enable_effect_authoring = False
    assert effect_ui.FLUIDSIM_PT_custom_effects.poll(bpy.context)
    assert not workspace.FLUIDSIM_PT_effect_warp_code.poll(bpy.context)
    report["simulation_playback_tested"] = False
    check_playback_with_authoring_off(package_name, prefs, device, report)


if __name__ == "__main__":
    report_path = Path(os.environ["FLUIDSIM_AUTHORING_REPORT"])
    report = {"passed": False, "utc": datetime.now(timezone.utc).isoformat()}
    try:
        main(report)
        report["passed"] = True
    except BaseException as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("EFFECT-AUTHORING-UPDATE-ACCEPTANCE-PASS", flush=True)
    bpy.ops.wm.quit_blender()
