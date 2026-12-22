"""Focused contracts for transactional Guided Setup composition."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import types
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[2]


def _load_source_roles(monkeypatch):
    fake_bpy = types.ModuleType("bpy")

    class Operator:
        def report(self, levels, message):
            self.reports.append((set(levels), message))

    def prop(**kwargs):
        return kwargs.get("default")

    fake_bpy.types = SimpleNamespace(Operator=Operator)
    fake_bpy.props = SimpleNamespace(
        BoolProperty=prop,
        EnumProperty=prop,
        IntProperty=prop,
        StringProperty=prop,
    )
    fake_bpy.ops = SimpleNamespace(
        fluidsim=SimpleNamespace(preview_start=lambda: {"FINISHED"})
    )
    monkeypatch.setitem(sys.modules, "bpy", fake_bpy)
    monkeypatch.setitem(sys.modules, "bpy.props", fake_bpy.props)

    package = types.ModuleType("artist_setup_package")
    package.__path__ = []
    domains = types.ModuleType("artist_setup_package.operator_domains")
    domains.__path__ = []
    blender = types.ModuleType("artist_setup_package.blender")
    blender.__path__ = []
    common = types.ModuleType("artist_setup_package.operator_domains.common")

    class SessionBase:
        pass

    common._FLUIDSIM_OT_session_base = SessionBase

    setup_module = types.ModuleType("artist_setup_package.blender.setup_wizard")
    setup_module.setup_selected = lambda *_args: SimpleNamespace(
        message="Scene configured", warnings=()
    )
    for name, module in (
        ("artist_setup_package", package),
        ("artist_setup_package.operator_domains", domains),
        ("artist_setup_package.operator_domains.common", common),
        ("artist_setup_package.blender", blender),
        ("artist_setup_package.blender.setup_wizard", setup_module),
    ):
        monkeypatch.setitem(sys.modules, name, module)

    path = ROOT / "fluidSim_warp_blender51/operator_domains/source_roles.py"
    spec = importlib.util.spec_from_file_location(
        "artist_setup_package.operator_domains.source_roles", path
    )
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module, fake_bpy, setup_module


def _operator_context():
    return SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(status="")),
    )


def _operator(module, *, start_preview):
    operator = module.FLUIDSIM_OT_setup_scene()
    operator.mode = "QUICK_LIQUID"
    operator.preset_id = ""
    operator.start_preview = start_preview
    operator.reports = []
    return operator


class _Tagged(SimpleNamespace):
    def __init__(self, tags=None, **attrs):
        super().__init__(**attrs)
        self._tags = dict(tags or {})

    def get(self, key, default=None):
        return self._tags.get(key, default)


def test_quick_setup_never_admits_the_domain_or_outputs_as_inputs():
    """B70: Select All + Quick Liquid must not tag the domain or outputs."""
    from fluidSim_warp_blender51.blender import setup_wizard

    def mesh(name, tags=None):
        return _Tagged(tags, name=name, type="MESH", fluidsim=SimpleNamespace(role="NONE"))

    liquid = mesh("Liquid")
    domain = mesh("Artist Domain")
    wizard_domain = mesh("FluidSim Domain", {setup_wizard.KIND_TAG: "DOMAIN"})
    owned_output = mesh("FluidSim Surface", {setup_wizard.KIND_TAG: "OUTPUT"})
    tagged_output = mesh("Old Surface", {"fluidsim_output_kind": "FluidSim Surface"})
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(domain_object=domain)),
        selected_objects=[liquid, domain, wizard_domain, owned_output, tagged_output],
    )

    assert setup_wizard._selected_meshes(context) == (liquid,)
    assert setup_wizard.reserved_object_reason(context.scene, liquid) == ""


@pytest.mark.parametrize("preset_fields", [("voxel_size", "flip_ratio"), ()])
def test_reused_domain_rollback_restores_transform_then_divisions(preset_fields):
    """B71: a 3 m / 25-division domain fitted to 6 m must roll back to 3 m / 25.

    ``voxel_size`` is derived (longest axis / divisions); restoring it before
    the transform re-derives 50 divisions against the fitted 6 m box.
    """
    from fluidSim_warp_blender51.blender.setup_wizard import (
        _record_domain_state,
        _SetupRollbackJournal,
    )

    class DomainSettings:
        def __init__(self, owner):
            self._owner = owner
            self.resolution_divisions = 25
            self.flip_ratio = 0.95

        @property
        def voxel_size(self):
            return max(self._owner.scale) / self.resolution_divisions

        @voxel_size.setter
        def voxel_size(self, value):
            self.resolution_divisions = max(8, round(max(self._owner.scale) / value))

    domain = SimpleNamespace(
        location=(0.0, 0.0, 0.0), rotation_euler=(0.0, 0.0, 0.0),
        scale=(3.0, 3.0, 3.0), display_type="WIRE", hide_render=True,
        show_in_front=True,
    )
    domain.fluidsim_domain = DomainSettings(domain)
    journal = _SetupRollbackJournal()
    _record_domain_state(journal, domain, preset_fields, "QUICK_LIQUID")

    # The wizard applies its preset cell size, fits to 6 m and keeps the cell.
    domain.fluidsim_domain.voxel_size = 0.12
    domain.fluidsim_domain.flip_ratio = 0.5
    domain.scale = (6.0, 6.0, 6.0)
    domain.fluidsim_domain.voxel_size = 0.12
    journal.rollback()

    assert domain.scale == (3.0, 3.0, 3.0)
    assert domain.fluidsim_domain.resolution_divisions == 25
    assert domain.fluidsim_domain.voxel_size == pytest.approx(0.12)
    if preset_fields:
        assert domain.fluidsim_domain.flip_ratio == 0.95


@pytest.mark.parametrize("placeholder", [1.0, 0.3, 3.0])
def test_preset_cell_size_does_not_depend_on_the_pre_fit_domain(placeholder):
    """B79: preview_water's 0.12 m cell must survive whatever box is refitted.

    Writing the preset through the derived voxel_size quantizes it against the
    pre-fit box (1 m -> 0.125, 0.3 m -> 0.0375 via the 8-division minimum).
    """
    from fluidSim_warp_blender51.blender import setup_wizard

    class DomainSettings:
        def __init__(self, size):
            self.size = size
            self.resolution_divisions = 64

        @property
        def voxel_size(self):
            return self.size / self.resolution_divisions

        @voxel_size.setter
        def voxel_size(self, value):
            self.resolution_divisions = max(8, round(self.size / value))

    domain_fs = DomainSettings(placeholder)
    preset = SimpleNamespace(settings={"voxel_size": 0.12, "flip_ratio": 0.95})
    domain_fs.voxel_size = preset.settings["voxel_size"]  # library.apply_preset
    # What the wizard used to fit to: the value quantized on the old box.
    quantized = domain_fs.voxel_size
    if placeholder != 3.0:
        assert quantized != pytest.approx(0.12, abs=1e-4)

    cell = setup_wizard._wizard_cell_size(domain_fs, preset)
    lo, hi = setup_wizard.align_bounds((0.0, 0.0, 0.0), (2.35, 1.0, 1.0), cell)
    domain_fs.size = max(b - a for a, b in zip(lo, hi))  # _fit_domain
    domain_fs.voxel_size = cell  # _fit_domain_keeping_voxel

    assert cell == pytest.approx(0.12)
    assert domain_fs.voxel_size == pytest.approx(0.12)
    no_preset = setup_wizard._wizard_cell_size(domain_fs, None)
    assert no_preset == pytest.approx(domain_fs.voxel_size)


def test_guided_setup_keeps_legacy_quality_behavior(monkeypatch):
    from fluidSim_warp_blender51.blender import quality_tiers, setup_wizard
    from fluidSim_warp_blender51.sim.quality_contract import SceneScale

    scene = SimpleNamespace(fluidsim=SimpleNamespace(quality="PREVIEW"))
    bounds = ((0.0, 0.0, 0.0), (2.0, 1.0, 1.0))
    monkeypatch.setattr(quality_tiers, "is_explicit", lambda scene: False)
    monkeypatch.setattr(quality_tiers, "scene_scale", lambda scene: SceneScale())
    monkeypatch.setattr(setup_wizard, "_world_bounds", lambda *args: bounds)
    monkeypatch.setattr(setup_wizard, "compute_domain_bounds", lambda *args, **kwargs: bounds)

    assert setup_wizard._tier_cell_size(scene, [], None, None) is None
    monkeypatch.setattr(quality_tiers, "is_explicit", lambda scene: True)
    assert setup_wizard._tier_cell_size(scene, [], None, None) == pytest.approx(0.02)


def test_setup_rollback_journal_unwinds_once_in_reverse_order():
    from fluidSim_warp_blender51.blender.setup_wizard import _SetupRollbackJournal

    calls = []
    journal = _SetupRollbackJournal()
    journal.record(lambda: calls.append("first"))
    journal.record(lambda: calls.append("second"))

    journal.rollback()
    journal.rollback()

    assert calls == ["second", "first"]


def test_output_rollback_preserves_existing_non_nodes_modifier():
    from fluidSim_warp_blender51.blender.setup_wizard import (
        _record_output_state,
        _SetupRollbackJournal,
    )

    class Modifier(dict):
        def __init__(self, pointer, name, modifier_type, node_group_marker=False):
            super().__init__()
            self._pointer = pointer
            self.name = name
            self.type = modifier_type
            if node_group_marker:
                self.node_group = "group"

        def as_pointer(self):
            return self._pointer

        def items(self):
            if self.type != "NODES":
                raise TypeError("this modifier type does not support IDProperties")
            return super().items()

    class Modifiers(list):
        pass

    class Output(dict):
        pass

    bevel = Modifier(1, "Artist Bevel", "BEVEL")
    output = Output()
    output.color = [0.1, 0.2, 0.3, 1.0]
    output.display_type = "WIRE"
    output.data = SimpleNamespace(materials=["artist material"])
    output.modifiers = Modifiers([bevel])
    journal = _SetupRollbackJournal()
    capture = _record_output_state(journal, output, ("fluidsim_owned",))

    output.modifiers.append(Modifier(2, "FluidSim Nodes", "NODES", True))
    output.display_type = "TEXTURED"
    output["fluidsim_owned"] = True
    capture()
    journal.rollback()

    assert output.modifiers == [bevel]
    assert not hasattr(bevel, "node_group")
    assert output.display_type == "WIRE"
    assert "fluidsim_owned" not in output


def test_rollback_preserves_later_callback_id_and_property():
    from fluidSim_warp_blender51.blender.setup_wizard import (
        _CreatedSetupIDs,
        _record_property_keys,
        _SetupRollbackJournal,
    )

    class Datablock:
        def __init__(self, pointer):
            self.pointer = pointer
            self.name = f"ID {pointer}"

        def as_pointer(self):
            return self.pointer

    class Registry(list):
        def remove(self, item, do_unlink=False):
            super().remove(item)

    owner = {"existing": "keep"}
    registry = Registry()
    callback_deleted_id = Datablock(1)
    callback_sentinel = Datablock(2)
    setup_id = Datablock(3)
    registry.extend((callback_deleted_id, setup_id))
    journal = _SetupRollbackJournal()
    created = _CreatedSetupIDs(journal)
    created.track(registry, callback_deleted_id, 0)
    created.track(registry, setup_id, 0)
    _record_property_keys(journal, owner, ("fluidsim_setup_id",))

    owner["fluidsim_setup_id"] = "setup-owned"
    owner["callback_sentinel"] = "preserve"
    registry.remove(callback_deleted_id)
    registry.append(callback_sentinel)
    journal.rollback()

    assert registry == [callback_sentinel]
    assert owner == {"existing": "keep", "callback_sentinel": "preserve"}


def test_setup_only_does_not_start_preview(monkeypatch):
    module, fake_bpy, _setup = _load_source_roles(monkeypatch)
    declaration = module.FLUIDSIM_OT_setup_scene.__annotations__["start_preview"]
    assert "default=False" in declaration.replace(" ", "")
    calls = []
    fake_bpy.ops.fluidsim.preview_start = lambda: calls.append(True) or {"FINISHED"}
    context = _operator_context()
    operator = _operator(module, start_preview=False)

    assert operator.execute(context) == {"FINISHED"}
    assert calls == []
    assert context.scene.fluidsim.status == "Scene configured"


def test_setup_and_preview_starts_only_after_setup_commits(monkeypatch):
    module, fake_bpy, setup = _load_source_roles(monkeypatch)
    calls = []

    def configured(*_args):
        calls.append("setup")
        return SimpleNamespace(message="Scene configured", warnings=())

    setup.setup_selected = configured

    def preview():
        calls.append("preview")
        return {"FINISHED"}

    fake_bpy.ops.fluidsim.preview_start = preview
    operator = _operator(module, start_preview=True)

    assert operator.execute(_operator_context()) == {"FINISHED"}
    assert calls == ["setup", "preview"]


@pytest.mark.parametrize(
    ("preview", "reason"),
    [
        (lambda: {"CANCELLED"}, "no playable window"),
        (lambda: (_ for _ in ()).throw(RuntimeError("window disappeared")),
         "window disappeared"),
    ],
)
def test_preview_failure_preserves_committed_setup(monkeypatch, preview, reason):
    module, fake_bpy, _setup = _load_source_roles(monkeypatch)
    context = _operator_context()

    def preview_with_status():
        context.scene.fluidsim.status = "no playable window"
        return preview()

    fake_bpy.ops.fluidsim.preview_start = preview_with_status
    operator = _operator(module, start_preview=True)

    assert operator.execute(context) == {"FINISHED"}
    assert context.scene.fluidsim.status == (
        f"Scene configured; preview could not start: {reason}"
    )
    assert operator.reports[-1] == ({"WARNING"}, context.scene.fluidsim.status)
