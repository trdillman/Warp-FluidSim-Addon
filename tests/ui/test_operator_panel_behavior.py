"""Operator and runtime regressions retained after the Properties UI migration.

Scene/Object authoring and the combined 1.0.255 View3D/Physics presentation are
exercised by the Properties UI suites and release integration contract.
"""

from __future__ import annotations

import ast
import importlib
import importlib.util
import inspect
import os
import struct
import sys
import textwrap
import time
import types
from types import SimpleNamespace

import pytest
from settings_doubles import full_settings, split_settings


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class _RnaProperty:
    """One registered RNA property's introspectable metadata."""

    def __init__(self, type, hard_min=None, hard_max=None):
        self.type = type
        self.hard_min = hard_min
        self.hard_max = hard_max


class _RnaPropertyGroup:
    """Model `bpy.types.PropertyGroup` assignment semantics.

    Real `IntProperty`/`FloatProperty` **silently clamp** an assignment into
    `[min, max]` and then fire `update=` with the *clamped* value.  Verified
    against Blender 5.1 with this add-on's own declarations:

        fs.max_particles = 120  -> 1024   (IntProperty(min=1024))
        fs.leaf_capacity  =  4  ->   64   (IntProperty(min=64))

    A `SimpleNamespace` stores whatever it is handed and fires nothing, so any
    production defect of the form "wrote a setting and never read it back" is
    invisible - the test asserts the value it just supplied.  Doubles for a
    library must reproduce the library's *surprising* behaviour; reproducing
    only the expected behaviour asserts nothing.
    """

    def __init__(self, properties, **values):
        object.__setattr__(self, "_rna_properties", dict(properties))
        object.__setattr__(self, "update_calls", [])
        object.__setattr__(self, "bl_rna", SimpleNamespace(properties=dict(properties)))
        for name, value in values.items():
            setattr(self, name, value)

    def __setattr__(self, name, value):
        prop = self._rna_properties.get(name)
        if prop is None:  # unregistered attribute: plain Python storage
            object.__setattr__(self, name, value)
            return
        if prop.type == "INT":
            value = int(value)
        elif prop.type == "FLOAT":
            # RNA floats are single precision.
            value = struct.unpack("f", struct.pack("f", float(value)))[0]
        if prop.hard_min is not None:
            value = max(value, prop.hard_min)
        if prop.hard_max is not None:
            value = min(value, prop.hard_max)
        object.__setattr__(self, name, value)
        self.update_calls.append((name, value))


# Mirrors fluidSim_warp_blender51/properties.py:729 and :750.
CAPACITY_RNA = {
    "leaf_capacity": _RnaProperty("INT", 64, 262_144),
    "max_particles": _RnaProperty("INT", 1024, 50_000_000),
}


def _install_bpy_stub(monkeypatch, *, device="cuda:7"):
    fake_bpy = types.ModuleType("bpy")
    fake_bpy.app = SimpleNamespace(handlers=SimpleNamespace(persistent=lambda fn: fn, load_post=[]))

    class _Operator:
        _poll_message = ""

        @classmethod
        def poll_message_set(cls, message):
            cls._poll_message = message

        def report(self, *_args, **_kwargs):
            return None

    class _Panel:
        pass

    class _UIList:
        pass

    class _AddonPreferences:
        pass

    def _prop(**kwargs):
        return kwargs.get("default")

    fake_bpy.types = SimpleNamespace(
        Operator=_Operator,
        Panel=_Panel,
        UIList=_UIList,
        AddonPreferences=_AddonPreferences,
    )
    fake_bpy.props = SimpleNamespace(
        BoolProperty=lambda **kwargs: _prop(**kwargs),
        BoolVectorProperty=lambda **kwargs: _prop(**kwargs),
        CollectionProperty=lambda **kwargs: _prop(**kwargs),
        EnumProperty=lambda **kwargs: _prop(**kwargs),
        FloatProperty=lambda **kwargs: _prop(**kwargs),
        FloatVectorProperty=lambda **kwargs: _prop(**kwargs),
        IntProperty=lambda **kwargs: _prop(**kwargs),
        PointerProperty=lambda **kwargs: _prop(**kwargs),
        StringProperty=lambda **kwargs: _prop(**kwargs),
    )
    fake_bpy.types.PropertyGroup = object
    fake_bpy.types.Text = object

    # Object must accept attribute assignment so register() can attach the
    # per-object pointers (obj.fluidsim, obj.fluidsim_domain); the builtin
    # ``object`` rejects setattr. Material/Image stay stubbed for the domain
    # material/image PointerProperty copy path (migration Task 3.2).
    class _Object:  # throwaway stand-in for bpy.types.Object
        pass

    class _Scene:  # throwaway stand-in for bpy.types.Scene (register() target)
        pass

    fake_bpy.types.Object = _Object
    fake_bpy.types.Scene = _Scene
    fake_bpy.types.Material = object
    fake_bpy.types.Image = object
    fake_bpy.path = SimpleNamespace(abspath=lambda value: value)
    fake_bpy.data = SimpleNamespace(collections={}, objects={})
    output = sys.modules.get("fluidSim_warp_blender51.blender.output_publication")
    if output is not None:
        monkeypatch.setattr(output, "bpy", fake_bpy)
    fake_bpy.context = SimpleNamespace(
        preferences=SimpleNamespace(
            addons={
                "fluidSim_warp_blender51": SimpleNamespace(
                    preferences=SimpleNamespace(device=device)
                )
            }
        ),
        screen=SimpleNamespace(areas=[]),
    )
    fake_bpy.utils = SimpleNamespace(
        register_class=lambda _cls: None,
        unregister_class=lambda _cls: None,
    )
    fake_mathutils = types.ModuleType("mathutils")
    fake_mathutils.Vector = lambda value: value
    monkeypatch.setitem(sys.modules, "bpy", fake_bpy)
    monkeypatch.setitem(sys.modules, "bpy.props", fake_bpy.props)
    monkeypatch.setitem(sys.modules, "mathutils", fake_mathutils)
    return fake_bpy


def _reload_module(name):
    prefix = f"{name}."
    operator_domain_prefix = "fluidSim_warp_blender51.operator_domains"
    for loaded_name in tuple(sys.modules):
        if (
            loaded_name == name
            or (name != "fluidSim_warp_blender51" and loaded_name.startswith(prefix))
            or (
                name == "fluidSim_warp_blender51.operators"
                and loaded_name.startswith(operator_domain_prefix)
            )
        ):
            sys.modules.pop(loaded_name, None)
    return importlib.import_module(name)


@pytest.mark.parametrize("location", ["installed repository/fluidsim_warp", "source/fluidSim_warp_blender51"])
def test_copy_bake_command_targets_shipped_runner_at_extension_root(monkeypatch, tmp_path, location):
    from pathlib import Path
    import shlex
    import subprocess

    fake_bpy = _install_bpy_stub(monkeypatch)
    rendering = _reload_module("fluidSim_warp_blender51.operator_domains.rendering")
    extension = tmp_path / location
    operator_file = extension / "operator_domains" / "rendering.py"
    operator_file.parent.mkdir(parents=True)
    operator_file.write_text("# installed operator module location\n")
    runner = extension / "release" / "run_headless_bake.py"
    runner.parent.mkdir()
    source_runner = Path(__file__).resolve().parents[2] / "fluidSim_warp_blender51/release/run_headless_bake.py"
    runner.write_bytes(source_runner.read_bytes())
    monkeypatch.setattr(rendering, "__file__", str(operator_file))
    monkeypatch.setattr(rendering._runtime, "_configured_device", lambda: "cuda:3")
    fake_bpy.data = SimpleNamespace(filepath=str(tmp_path / "saved scene.blend"))
    fake_bpy.app = SimpleNamespace(binary_path=str(tmp_path / "Blender 5.2/blender.exe"))
    fake_bpy.path = SimpleNamespace(abspath=lambda path: path)
    context = SimpleNamespace(
        scene=SimpleNamespace(name="Liquid Scene", fluidsim=SimpleNamespace(
            bake_start=3, bake_end=48, cache_path=str(tmp_path / "bake cache"), checkpoint_interval=7)),
        window_manager=SimpleNamespace(clipboard=""),
    )
    seen = []
    real_windows_join, real_posix_join = subprocess.list2cmdline, shlex.join

    def capture(join):
        def joined(args):
            seen.append(args)
            return join(args)
        return joined

    monkeypatch.setattr(subprocess, "list2cmdline", capture(real_windows_join))
    monkeypatch.setattr(shlex, "join", capture(real_posix_join))
    assert rendering.FLUIDSIM_OT_copy_bake_command().execute(context) == {"FINISHED"}
    assert len(seen) == 1
    args = seen[0]
    assert Path(args[args.index("--python") + 1]) == runner.resolve()
    assert Path(args[args.index("--python") + 1]).is_file()
    assert args[args.index("--scene") + 1] == "Liquid Scene"
    assert args[args.index("--device") + 1] == "cuda:3"
    assert args[args.index("--start") + 1] == "3"
    assert args[args.index("--checkpoint-interval") + 1] == "7"
    assert context.window_manager.clipboard


def test_reloading_addon_root_preserves_loaded_submodule_identities(monkeypatch):
    _install_bpy_stub(monkeypatch)
    from fluidSim_warp_blender51.sim import enums

    _reload_module("fluidSim_warp_blender51")

    assert sys.modules["fluidSim_warp_blender51.sim.enums"] is enums


def _pending_module():
    return importlib.import_module("fluidSim_warp_blender51.blender.pending_settings")


def test_validation_operator_uses_configured_device(monkeypatch):
    _install_bpy_stub(monkeypatch, device="cuda:3")
    operators = _reload_module("fluidSim_warp_blender51.operators")
    preferences = _reload_module("fluidSim_warp_blender51.preferences")
    monkeypatch.setattr(
        preferences,
        "probe_runtime",
        lambda: SimpleNamespace(cuda_devices=(SimpleNamespace(alias="cuda:3"),)),
    )

    seen = {}

    class _Result:
        name = "device route"
        passed = True

        def as_dict(self):
            return {"name": self.name, "passed": self.passed}

    fake_validation = types.ModuleType("fluidSim_warp_blender51.diagnostics.validation")

    def _run_all(device):
        seen["device"] = device
        return [_Result()]

    fake_validation.run_all = _run_all
    monkeypatch.setitem(
        sys.modules,
        "fluidSim_warp_blender51.diagnostics.validation",
        fake_validation,
    )
    import fluidSim_warp_blender51.diagnostics as diagnostics_pkg

    monkeypatch.setattr(diagnostics_pkg, "validation", fake_validation, raising=False)
    monkeypatch.setattr(
        operators._operator_runtime,
        "_bridge",
        lambda: SimpleNamespace(session=lambda: SimpleNamespace(validation_results=[])),
    )
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    )

    result = operators.FLUIDSIM_OT_run_validation().execute(context)

    assert result == {"FINISHED"}
    assert seen["device"] == "cuda:3"


@pytest.mark.parametrize(("outcome", "message"), [
    (None, "No applied pending snapshot is available"),
    (False, "Some pending values could not be restored from the applied snapshot"),
])
def test_pending_revert_distinguishes_missing_and_incomplete_snapshot(monkeypatch, outcome, message):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    pending = SimpleNamespace(revert_pending_values=lambda _scene: outcome)
    monkeypatch.setattr(operators._operator_runtime, "_pending", lambda: pending)
    op = operators.FLUIDSIM_OT_revert_pending()
    reports = []
    op.report = lambda level, text: reports.append((level, text))

    assert op.execute(SimpleNamespace(scene=SimpleNamespace())) == {"CANCELLED"}
    assert reports == [({"WARNING"}, message)]


def test_pending_operators_route_context_scene_and_contain_failures(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    scene = SimpleNamespace(fluidsim=SimpleNamespace())
    calls = []
    fake_bridge = SimpleNamespace(
        apply_pending_reinitialize=lambda actual: (
            calls.append(("reinit", actual)) or True
        ),
        apply_pending_reset=lambda actual: calls.append(("reset", actual)) or True,
        revert_pending_values=lambda actual: calls.append(("revert", actual)) or True,
    )
    monkeypatch.setattr(operators._operator_runtime, "_pending", lambda: fake_bridge)
    context = SimpleNamespace(scene=scene)

    assert operators.FLUIDSIM_OT_apply_pending_reinitialize().execute(context) == {
        "FINISHED"
    }
    assert operators.FLUIDSIM_OT_apply_pending_reset().execute(context) == {"FINISHED"}
    assert operators.FLUIDSIM_OT_revert_pending().execute(context) == {"FINISHED"}
    assert calls == [("reinit", scene), ("reset", scene), ("revert", scene)]

    fake_bridge.apply_pending_reset = lambda _scene: (_ for _ in ()).throw(
        RuntimeError("blocked")
    )
    assert operators.FLUIDSIM_OT_apply_pending_reset().execute(context) == {"CANCELLED"}


def test_multi_frame_step_resyncs_scene_before_every_simulated_frame(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    scene = SimpleNamespace()
    sess = SimpleNamespace(active=True, error="")
    calls = []
    fake_bridge = SimpleNamespace(
        session=lambda: sess,
        sync_scene_to_solver=lambda actual_scene, actual_sess: calls.append(
            ("sync", actual_scene, actual_sess)
        ),
        step_frame=lambda actual_scene, actual_sess: calls.append(
            ("step", actual_scene, actual_sess)
        ),
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: fake_bridge)
    operator = operators.FLUIDSIM_OT_step()
    operator.frames = 3

    assert operator.execute(SimpleNamespace(scene=scene)) == {"FINISHED"}
    assert [kind for kind, _scene, _sess in calls] == [
        "sync",
        "step",
        "sync",
        "step",
        "sync",
        "step",
    ]
    assert all(
        actual_scene is scene and actual_sess is sess
        for _kind, actual_scene, actual_sess in calls
    )


def test_export_frame_invoke_opens_file_selector(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    calls = []
    context = SimpleNamespace(
        window_manager=SimpleNamespace(fileselect_add=lambda op: calls.append(op))
    )
    op = operators.FLUIDSIM_OT_export_frame()

    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert calls == [op]


def test_undo_metadata_is_limited_to_mutating_operators(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")

    undoable = {
        operators.FLUIDSIM_OT_setup_scene,
        operators.FLUIDSIM_OT_tag_object,
        operators.FLUIDSIM_OT_clear_error,
        operators.FLUIDSIM_OT_apply_capacity_suggestion,  # REVIEW-011
    }
    not_undoable = {
        operators.FLUIDSIM_OT_initialize,
        operators.FLUIDSIM_OT_release,
        operators.FLUIDSIM_OT_run_validation,
        operators.FLUIDSIM_OT_run_benchmark,
        operators.FLUIDSIM_OT_write_report,
        operators.FLUIDSIM_OT_export_frame,
        operators.FLUIDSIM_OT_export_cache_sequence,
    }

    for cls in undoable:
        assert "UNDO" in getattr(cls, "bl_options", set()), cls.__name__
    for cls in not_undoable:
        assert "UNDO" not in getattr(cls, "bl_options", set()), cls.__name__


def test_liquid_view_hidden_state_round_trips_both_visibility_toggles(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    refreshes = []
    monkeypatch.setattr(
        properties,
        "_request_output_refresh",
        lambda _self, _context: refreshes.append(True),
    )
    state = SimpleNamespace(
        liquid_view_mode="SURFACE", show_surface=False, show_particles=False
    )

    assert "HIDDEN" in {item[0] for item in properties.LIQUID_VIEW_ITEMS}
    properties._sync_liquid_view_mode(state, None)
    assert state.liquid_view_mode == "HIDDEN"

    state.show_surface = True
    state.show_particles = True
    properties._apply_liquid_view_mode(state, None)
    assert (state.show_surface, state.show_particles) == (False, False)
    assert len(refreshes) == 2


def test_render_icons_move_their_own_eye_and_leave_the_other_alone(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    monkeypatch.setattr(properties, "_request_output_refresh", lambda _self, _context: None)
    state = SimpleNamespace(
        liquid_view_mode="SURFACE", show_surface=True, show_particles=False,
        view_surface=True, view_particles=False,
        view_surface_overridden=False, view_particles_overridden=False)

    # Split the particles eye from the render flag: render on, eye still off.
    state.show_particles = True
    properties._sync_liquid_view_mode(state, None)
    assert state.view_particles is True            # the changed flag drags its eye
    state.view_particles = False                    # the artist closes the eye
    properties._view_particles_changed(state, None)
    assert state.view_particles_overridden is True
    # Turning the surface render flag off moves only the surface eye.
    state.show_surface = False
    properties._sync_liquid_view_mode(state, None)
    assert (state.view_surface, state.view_particles) == (False, False)
    # Picking a Render Outputs menu value moves the eyes of the flags it changes
    # only: particles were already rendered, so their closed eye stays closed.
    state.liquid_view_mode = "SURFACE_PARTICLES"
    properties._apply_liquid_view_mode(state, None)
    assert (state.view_surface, state.view_particles) == (True, False)
    # Future edits of the same render flag also preserve the eye override.
    state.show_particles = False
    properties._sync_liquid_view_mode(state, None)
    state.show_particles = True
    properties._sync_liquid_view_mode(state, None)
    assert state.view_particles is False


class _PermissiveSettings:
    """Settings stand-in that answers any property read.

    Panel greyout tests care about one toggle at a time; enumerating every
    unrelated property a panel happens to read would bury the assertion and
    break on every new control.  Unnamed properties read as ``0`` -- falsy, and
    safe for the ``> 0`` comparisons panels make.
    """

    def __init__(self, values):
        self.__dict__.update(values)

    def __getattr__(self, name):
        return 0


class _Layout:
    """Model `bpy.types.UILayout`, including greyout inheritance.

    `uiLayoutRow` / `uiLayoutColumn` copy the parent's `enabled` and `redalert`
    into the new sub-layout at *creation* time ("Children of disabled items
    automatically get disabled", `ui_item_init_from_parent`).  The consequence
    that matters for panel code is that greyout is a property of the layout a
    control was drawn into, not of the control -- so a master toggle drawn into
    the layout it disables locks itself off permanently, and no amount of
    reading `layout.props` will reveal that.  `prop_states` records the
    effective state each control was drawn under so tests can assert on it.

    Because inheritance is snapshotted at creation, the fake is only faithful
    for panels that set `enabled` before drawing into a sub-layout.  Every site
    in `panels.py` does; `test_panels_set_greyout_before_drawing_into_it`
    pins that so this fake cannot quietly drift out of agreement with Blender.
    """

    def __init__(self, _root=None, _box_scope=(), _enabled=True, _alert=False):
        if _root is None:
            self.labels = []
            self.operators = []
            self.props = []
            self.prop_calls = []
            self.prop_enum_calls = []
            self.prop_scopes = []
            self.prop_states = []
            self.popovers = []
            self._root = self
            self._next_box_id = 0
        else:
            self.labels = _root.labels
            self.operators = _root.operators
            self.props = _root.props
            self.prop_calls = _root.prop_calls
            self.prop_enum_calls = _root.prop_enum_calls
            self.prop_scopes = _root.prop_scopes
            self.prop_states = _root.prop_states
            self.popovers = _root.popovers
            self._root = _root
        self._box_scope = _box_scope
        self.enabled = _enabled
        self.alert = _alert

    def _record_state(self, name):
        self.prop_states.append(
            {"name": name, "enabled": self.enabled, "alert": self.alert}
        )

    def drawn_enabled(self, name):
        """Effective greyout of `name`, or None if it was never drawn."""
        states = [s["enabled"] for s in self.prop_states if s["name"] == name]
        if not states:
            return None
        assert len(set(states)) == 1, f"{name} drawn with conflicting greyout"
        return states[0]

    def column(self, align=False, heading=""):
        return _Layout(self._root, self._box_scope, self.enabled, self.alert)

    def row(self, align=False):
        return _Layout(self._root, self._box_scope, self.enabled, self.alert)

    def box(self):
        self._root._next_box_id += 1
        return _Layout(
            self._root,
            self._box_scope + (self._root._next_box_id,),
            self.enabled,
            self.alert,
        )

    def grid_flow(self, **_kwargs):
        # `draw_property_grid` draws into a grid_flow sub-layout; model it as a
        # child layout so props drawn through it still reach the shared root.
        return _Layout(self._root, self._box_scope, self.enabled, self.alert)

    def separator(self):
        return None

    def prop(self, *args, **kwargs):
        if len(args) >= 2:
            self.props.append(args[1])
            # ``data`` records the RNA owner (``args[0]``) the control was bound
            # to, so tests can assert *which* datablock a panel edits (e.g. the
            # Physics domain panel editing ``obj.fluidsim_domain`` rather than
            # ``scene.fluidsim``). Additive: existing callers read ``name``/kwargs.
            self.prop_calls.append({"name": args[1], "data": args[0], **kwargs})
            self.prop_scopes.append({"name": args[1], "boxes": self._box_scope})
            self._record_state(args[1])
        return None

    def prop_enum(self, _data, name, value, **kwargs):
        self.props.append(name)
        self.prop_enum_calls.append({"name": name, "value": value, **kwargs})
        self.prop_scopes.append({"name": name, "boxes": self._box_scope})
        self._record_state(name)
        return None

    def label(self, text="", icon="NONE"):
        self.labels.append({"text": text, "icon": icon})

    def operator(self, operator_id, **kwargs):
        # `enabled`/`alert` record the effective greyout/red-alert state of the
        # sub-layout the operator was drawn into (operators, unlike props, carry
        # no `prop_states` entry). Additive keys; existing tests read `["id"]`
        # and specific kwargs only.
        self.operators.append(
            {"id": operator_id, "enabled": self.enabled, "alert": self.alert, **kwargs}
        )
        return SimpleNamespace()

    def popover(self, **kwargs):
        self.popovers.append(kwargs)
        return None


def test_capacity_dialog_never_displays_scene_mirror_fallback(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    domain_settings = SimpleNamespace()
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(
            domain_object=SimpleNamespace(fluidsim_domain=domain_settings),
            max_particles=987_654_321,
        )
    )
    monkeypatch.setattr(
        operators._operator_runtime,
        "_solver_settings",
        lambda: SimpleNamespace(build_settings=lambda _scene: SimpleNamespace()),
    )
    context = SimpleNamespace(scene=scene)
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.layout = _Layout()
    op.suggestion_label = "Safe"
    op.changes_json = '{"max_particles": 4096}'
    op.estimated_bytes = "1024"
    op.budget_bytes = "2048"

    op.draw(context)

    change_label = next(
        label["text"]
        for label in op.layout.labels
        if label["text"].startswith("max_particles:")
    )
    assert change_label.startswith("max_particles: None ")
    assert change_label.endswith(" 4,096")
    assert "987,654,321" not in change_label


def test_initialize_operator_passes_explicit_memory_override(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    seen = []
    solver = SimpleNamespace(
        device="cuda:0",
        grid=SimpleNamespace(capacity=1),
        particles=SimpleNamespace(capacity=1),
    )
    bridge = SimpleNamespace(
        initialize_session=lambda scene, **kwargs: (
            seen.append((scene, kwargs)) or SimpleNamespace(solver=solver)
        )
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    op = operators.FLUIDSIM_OT_initialize()
    op.ignore_memory_safeguard = True

    assert op.execute(SimpleNamespace(scene=scene)) == {"FINISHED"}
    assert seen == [(scene, {"ignore_memory_safeguard": True})]


def test_capacity_option_changes_nothing_until_approval_then_retries(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="preserve_simulation",
        label="Preserve authored domain and resolution",
        changes={"max_particles": 4_000_000, "leaf_capacity": 16_384},
        estimated_bytes=1024,
        budget_bytes=2048,
    )
    plan = SimpleNamespace(
        scene_signature="scene-v1", suggestions=(suggestion,), blockers=()
    )
    domain_settings = _RnaPropertyGroup(
        CAPACITY_RNA,
        max_particles=2_000_000,
        leaf_capacity=8192,
    )
    domain = SimpleNamespace(
        fluidsim_domain=domain_settings,
        location=(0.0, 0.0, 0.0),
        dimensions=(4.0, 4.0, 4.0),
    )
    fs = SimpleNamespace(
        domain_object=domain,
        status="Capacity warning",
        max_particles=111_111,
        leaf_capacity=111,
    )
    scene = SimpleNamespace(fluidsim=fs)
    initialized = []
    bridge = SimpleNamespace(
        session=lambda: SimpleNamespace(capacity_plan=plan),
        refresh_capacity_plan=lambda actual: plan,
        clear_error=lambda actual: None,
        initialize_session=lambda actual: (
            initialized.append(actual)
            or SimpleNamespace(solver=SimpleNamespace(device="cuda:0"))
        ),
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    dialogs = []
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda actual, width: (
                dialogs.append((actual, width)) or {"RUNNING_MODAL"}
            )
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "preserve_simulation"

    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert dialogs == [(op, 560)]
    assert domain_settings.max_particles == 2_000_000
    assert domain_settings.leaf_capacity == 8192
    assert op.expected_scene_signature == "scene-v1"
    assert op.execute(context) == {"FINISHED"}
    assert domain_settings.max_particles == 4_000_000
    assert domain_settings.leaf_capacity == 16_384
    assert fs.max_particles == 111_111
    assert fs.leaf_capacity == 111
    assert initialized == [scene]
    # RNA fires update= on every accepted write; approval must not skip them.
    assert ("max_particles", 4_000_000) in domain_settings.update_calls
    assert ("leaf_capacity", 16_384) in domain_settings.update_calls


def test_capacity_option_refuses_when_rna_clamps_the_approved_value(monkeypatch):
    """A silently clamped write must not be reported as an approved change.

    `capacity_planner` can propose a `leaf_capacity` below the RNA floor of 64
    (`balanced` takes `min(base, prod(leaf_dims))`, which is small on a compact
    domain).  RNA clamps the write upward, so the scene ends up reserving MORE
    memory than the dialog's estimate promised - the exact quantity the
    approval flow exists to bound.  Applying the option must fail loudly and
    roll back, not report success against a value that was never stored.
    """
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="balanced",
        label="Balanced",
        changes={"leaf_capacity": 32},  # below the declared min of 64
        estimated_bytes=1024,
        budget_bytes=2048,
    )
    plan = SimpleNamespace(
        scene_signature="scene-v1", suggestions=(suggestion,), blockers=()
    )
    domain_settings = _RnaPropertyGroup(
        CAPACITY_RNA,
        max_particles=2_000_000,
        leaf_capacity=8192,
    )
    domain = SimpleNamespace(
        fluidsim_domain=domain_settings,
        location=(0.0, 0.0, 0.0),
        dimensions=(4.0, 4.0, 4.0),
    )
    fs = SimpleNamespace(
        domain_object=domain,
        status="Capacity warning",
        max_particles=111_111,
        leaf_capacity=111,
    )
    scene = SimpleNamespace(fluidsim=fs)
    initialized = []
    bridge = SimpleNamespace(
        session=lambda: SimpleNamespace(capacity_plan=plan),
        refresh_capacity_plan=lambda actual: plan,
        clear_error=lambda actual: None,
        initialize_session=lambda actual: (
            initialized.append(actual)
            or SimpleNamespace(solver=SimpleNamespace(device="cuda:0"))
        ),
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda actual, width: {"RUNNING_MODAL"}
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "balanced"

    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert op.execute(context) == {"CANCELLED"}
    # Rolled back to the authored value, and no solver started against a
    # capacity the user never approved.
    assert domain_settings.leaf_capacity == 8192
    assert fs.leaf_capacity == 111
    assert initialized == []
    assert "not applied" in fs.status.lower()
    assert "leaf_capacity" in fs.status


def test_capacity_option_refuses_without_designated_domain(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="safe",
        label="Safe",
        changes={"max_particles": 4096},
        estimated_bytes=1024,
        budget_bytes=2048,
    )
    plan = SimpleNamespace(
        scene_signature="scene-v1", suggestions=(suggestion,), blockers=()
    )
    fs = SimpleNamespace(
        domain_object=None,
        status="Capacity warning",
        max_particles=111_111,
    )
    scene = SimpleNamespace(fluidsim=fs)
    initialized = []
    bridge = SimpleNamespace(
        session=lambda: SimpleNamespace(capacity_plan=plan),
        refresh_capacity_plan=lambda actual: plan,
        clear_error=lambda actual: None,
        initialize_session=lambda actual: initialized.append(actual),
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda actual, width: {"RUNNING_MODAL"}
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "safe"

    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert op.execute(context) == {"CANCELLED"}
    assert fs.max_particles == 111_111
    assert initialized == []
    assert fs.status == "Capacity option cannot apply without a designated domain"


def _capacity_bounds_scene(monkeypatch, domain_overrides=None):
    """An operator, scene and domain for an option that resizes the domain."""
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="shrink",
        label="Tighten the domain",
        changes={"max_particles": 4_000_000, "domain_min": (0.0, 0.0, 0.0), "domain_max": (2.0, 2.0, 2.0)},
        estimated_bytes=1024,
        budget_bytes=2048,
    )
    plan = SimpleNamespace(scene_signature="scene-v1", suggestions=(suggestion,), blockers=())
    domain_settings = _RnaPropertyGroup(CAPACITY_RNA, max_particles=2_000_000, leaf_capacity=8192)
    domain = SimpleNamespace(
        fluidsim_domain=domain_settings,
        location=(0.0, 0.0, 0.0),
        dimensions=(4.0, 4.0, 4.0),
        rotation_euler=(0.0, 0.0, 0.0),
        parent=None,
    )
    for name, value in (domain_overrides or {}).items():
        setattr(domain, name, value)
    fs = SimpleNamespace(domain_object=domain, status="Capacity warning")
    scene = SimpleNamespace(fluidsim=fs)
    initialized = []
    bridge = SimpleNamespace(
        session=lambda: SimpleNamespace(capacity_plan=plan),
        refresh_capacity_plan=lambda actual: plan,
        clear_error=lambda actual: None,
        initialize_session=lambda actual: (
            initialized.append(actual)
            or SimpleNamespace(solver=SimpleNamespace(device="cuda:0"))
        ),
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    monkeypatch.setattr(
        operators._operator_runtime,
        "_solver_settings",
        lambda: SimpleNamespace(
            build_settings=lambda _scene: SimpleNamespace(
                domain_min=(0.0, 0.0, 0.0), domain_max=(9.0, 9.0, 9.0)
            )
        ),
    )
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(invoke_props_dialog=lambda actual, width: {"RUNNING_MODAL"}),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "shrink"
    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    return op, context, domain, domain_settings, fs, initialized


def test_capacity_option_resizes_the_domain_then_retries(monkeypatch):
    op, context, domain, domain_settings, fs, initialized = _capacity_bounds_scene(monkeypatch)

    assert op.execute(context) == {"FINISHED"}

    assert domain_settings.max_particles == 4_000_000
    assert domain.location == (1.0, 1.0, 1.0)
    assert domain.dimensions == (2.0, 2.0, 2.0)
    assert initialized == [context.scene]


def test_capacity_option_that_cannot_resize_the_domain_changes_nothing(monkeypatch):
    op, context, domain, domain_settings, fs, initialized = _capacity_bounds_scene(
        monkeypatch, {"parent": object()}
    )

    assert op.execute(context) == {"CANCELLED"}

    assert domain_settings.max_particles == 2_000_000
    assert (domain.location, domain.dimensions) == ((0.0, 0.0, 0.0), (4.0, 4.0, 4.0))
    assert initialized == []
    assert fs.status.startswith("Capacity option was not applied:")
    assert "unparented" in fs.status


def test_panels_set_greyout_before_drawing_into_a_sub_layout(monkeypatch):
    """Guard the assumption `_Layout` is built on.

    Blender snapshots `enabled` into a sub-layout when the sub-layout is
    created, so `sub = col.column(); sub.prop(...); sub.enabled = False` does
    not behave like the same three statements reordered.  `_Layout` models the
    snapshot; if panel code ever assigns greyout after drawing into the target,
    the fake and Blender part ways and the greyout tests above go quietly
    wrong.  Fail here instead, where the cause is legible.
    """
    _install_bpy_stub(monkeypatch)
    panels = _reload_module("fluidSim_warp_blender51.panels")
    tree = ast.parse(inspect.getsource(panels))
    offenders = []
    for func in ast.walk(tree):
        if not isinstance(func, ast.FunctionDef):
            continue
        # ast.walk is breadth-first, so collect (line, event) and replay in
        # source order -- the whole point of this check is the ordering.
        # Rank orders events sharing a line: a name rebound to a fresh
        # sub-layout (`row = layout.row()`, reused several times per function)
        # starts a new layout with a clean slate, exactly as in Blender.
        events = []
        for node in ast.walk(func):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                target = node.func.value
                if node.func.attr in {
                    "prop",
                    "prop_enum",
                    "operator",
                    "label",
                } and isinstance(target, ast.Name):
                    events.append((node.lineno, 1, "draw", target.id, None))
            elif isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        events.append((node.lineno, 0, "rebind", tgt.id, None))
                    elif (
                        isinstance(tgt, ast.Attribute)
                        and tgt.attr in {"enabled", "alert"}
                        and isinstance(tgt.value, ast.Name)
                    ):
                        events.append((node.lineno, 2, "set", tgt.value.id, tgt.attr))
        drawn_into = set()
        for lineno, _rank, kind, name, attr in sorted(events):
            if kind == "rebind":
                drawn_into.discard(name)
            elif kind == "draw":
                drawn_into.add(name)
            elif name in drawn_into:
                offenders.append(
                    f"{func.name}: {name}.{attr} set at line {lineno}, "
                    "after drawing into it"
                )
    assert offenders == []


def test_realtime_property_callbacks_request_surface_or_output_refresh(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    from fluidSim_warp_blender51.blender.pending_settings import SceneUpdate

    calls = []
    scene = SimpleNamespace()
    fake_bridge = SimpleNamespace(
        request_scene_update=lambda scene, action: calls.append((scene, action))
    )
    import fluidSim_warp_blender51.blender as blender_pkg

    monkeypatch.setattr(blender_pkg, "pending_settings", fake_bridge, raising=False)

    properties._request_surface_refresh(None, SimpleNamespace(scene=scene))
    properties._request_output_refresh(None, SimpleNamespace(scene=scene))

    assert calls == [
        (scene, SceneUpdate.SURFACE),
        (scene, SceneUpdate.OUTPUT),
    ]


def test_hot_solver_property_callback_requests_live_update(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    from fluidSim_warp_blender51.blender.pending_settings import SceneUpdate

    calls = []
    scene = SimpleNamespace()
    fake_bridge = SimpleNamespace(
        request_scene_update=lambda scene, action: calls.append((scene, action))
    )
    import fluidSim_warp_blender51.blender as blender_pkg

    monkeypatch.setattr(blender_pkg, "pending_settings", fake_bridge, raising=False)

    properties._request_live(None, SimpleNamespace(scene=scene))

    assert calls == [(scene, SceneUpdate.LIVE)]


def test_live_solver_settings_apply_without_resetting_particle_state(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")

    particle_state = object()
    solver = SimpleNamespace(
        settings=SimpleNamespace(flip_ratio=0.95, cfl=1.0),
        particles=particle_state,
    )
    sess = scene_bridge.session()
    sess.solver = solver
    reset_calls = []
    monkeypatch.setattr(sess, "reset", lambda _scene: reset_calls.append("reset"))
    scene = SimpleNamespace(
        fluidsim=split_settings(full_settings(flip_ratio=0.25, cfl=2.0, status="")),
        use_gravity=False,
        gravity=(0.0, 0.0, -9.81),
    )
    sess.scene_identity = id(scene)

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)

    assert solver.settings.flip_ratio == 0.25
    assert solver.settings.cfl == 2.0
    assert solver.particles is particle_state
    assert reset_calls == []
    assert scene.fluidsim.status == ""


def test_live_setting_errors_are_atomic_contained_and_visible(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    settings = SimpleNamespace(sample_type="previous", flip_ratio=0.9)
    solver = SimpleNamespace(settings=settings, particles=object())
    sess = scene_bridge.session()
    sess.solver = solver
    scene = SimpleNamespace(
        fluidsim=split_settings(full_settings(
            sample_type="NOT_A_REAL_ENUM", flip_ratio=0.2, status="Frame 8"
        )),
        use_gravity=False,
        gravity=(0.0, 0.0, -9.81),
    )
    sess.scene_identity = id(scene)

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)

    assert sess.solver is solver
    assert settings.sample_type == "previous"
    assert settings.flip_ratio == 0.9
    assert "NOT_A_REAL_ENUM" in sess.current_error(scene)
    assert scene.fluidsim.status.startswith("Live settings error:")


def test_liquid_sampling_is_reset_tier_and_does_not_mutate_live_reference(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")

    settings = SimpleNamespace(particles_per_voxel=8.0)
    solver = SimpleNamespace(settings=settings, particles=object())
    sess = scene_bridge.session()
    sess.solver = solver
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(particles_per_voxel=12.0, status="Frame 4"),
        use_gravity=False,
        gravity=(0.0, 0.0, -9.81),
    )
    sess.scene_identity = scene_bridge.scene_identity(scene)

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)

    assert settings.particles_per_voxel == 8.0
    assert "particles_per_voxel" in _pending_module()._RESET_SETTING_FIELDS
    assert "particles_per_voxel" not in _pending_module()._LIVE_SETTING_FIELDS


def test_live_gravity_uses_scene_or_custom_branch_without_reset(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    settings = SimpleNamespace(gravity=(0.0, 0.0, 0.0))
    sess = scene_bridge.session()
    sess.solver = SimpleNamespace(settings=settings, particles=object())
    scene = SimpleNamespace(
        fluidsim=split_settings(full_settings(
            gravity=(1.0, 2.0, 3.0), use_scene_gravity=True, status="stats"
        )),
        use_gravity=True,
        gravity=(0.0, 0.0, -4.0),
    )
    sess.scene_identity = id(scene)

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)
    assert settings.gravity == (0.0, 0.0, -4.0)

    scene.fluidsim.domain_object.fluidsim_domain.use_scene_gravity = False
    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)
    assert settings.gravity == (1.0, 2.0, 3.0)
    assert scene.fluidsim.status == "stats"


def test_inactive_live_update_status_is_truthful(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    scene_bridge.session().solver = None
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status=""))

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.LIVE)

    assert scene.fluidsim.status == "Live setting stored; applies on initialization"


def test_timeline_reset_reapplies_settings_and_resets_session_behavior(monkeypatch):
    from fluidSim_warp_blender51.sim import memory_safety

    # Cutover releases the outgoing (mocked) solver's device memory; this
    # contract is host-side and doesn't need a real CUDA device to exercise.
    monkeypatch.setattr(memory_safety, "release_cuda_memory", lambda *_a, **_kw: None)
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    from fluidSim_warp_blender51.blender import simulation_admission
    from fluidSim_warp_blender51.blender import effects
    monkeypatch.setattr(effects, "build_effect_stack_for_admission", lambda scene: ())
    monkeypatch.setattr(effects, "publish_admitted_effects", lambda scene, instances: None)
    importlib.import_module("fluidSim_warp_blender51.blender.sources")
    import fluidSim_warp_blender51.blender.output_publication as output_publication
    from fluidSim_warp_blender51.sim.solver import SolverSettings

    events = []
    solver = SimpleNamespace(
        device="cuda:0",
        settings=SolverSettings(max_particles=4096, flip_ratio=0.95, max_substeps=2),
        particles=SimpleNamespace(capacity=4096),
        sourcing=SimpleNamespace(plans=(), last_apply_result={}),
        reset=lambda: events.append(
            ("reset", solver.settings.flip_ratio, solver.settings.max_substeps)
        ),
        set_source_batch=lambda descriptors=(), plans=(): events.append(
            ("sources", tuple(descriptors), tuple(plans))
        ),
        set_colliders=lambda values: events.append(("colliders", tuple(values))),
        set_force_fields=lambda values: events.append(("forces", tuple(values))),
        set_height_source=lambda value: events.append(("height", value)),
        set_custom_snippets=lambda values: (
            events.append(("snippets", tuple(values))) or ()
        ),
        release=lambda: events.append("old-release"),
    )
    sess = scene_bridge.session()
    sess.solver = solver
    sess.scene_identity = None
    sess.start_frame = 99
    sess.cache_written_start = 2
    sess.cache_written_end = 8
    sess.cache_settings_records = {2: object()}
    sess.last_frame = 8
    sess.frame_stats = [{"frame": 8}]

    class Inputs:
        def clear(self):
            events.append("inputs-clear")

        def materialize_device_meshes(self, descriptors, colliders, device):
            events.append(("materialize", tuple(descriptors), tuple(colliders), device))

    class Snapshot:
        frame_start = 3
        settings = SolverSettings(
            device="cuda:0", max_particles=4096, flip_ratio=0.2, max_substeps=3
        )
        capacity_plan = SimpleNamespace(blockers=())
        descriptors = ("source",)
        extra_plans = ("plan",)
        colliders = ("collider",)
        force_fields = ("force",)
        height_source = "height-source"
        snippets = ("snippet",)
        effects = ()
        seeds = ("seed",)
        configured_device = "cuda:0"

        def __init__(self):
            self.inputs = Inputs()
            self.release_calls = 0

        def transfer_scene_inputs(self):
            value, self.inputs = self.inputs, None
            return value

        def release_transients(self):
            self.release_calls += 1
            if self.inputs is not None:
                self.inputs.clear()
                self.inputs = None

    snapshot = Snapshot()
    preflight_calls = []

    def preflight(_owner, _scene, **kwargs):
        preflight_calls.append(kwargs)
        return snapshot, None

    monkeypatch.setattr(
        simulation_admission.SimulationAdmission, "_preflight", preflight
    )
    candidate = SimpleNamespace(
        device="cuda:0",
        settings=snapshot.settings,
        particles=SimpleNamespace(capacity=4096),
    )
    monkeypatch.setattr(
        simulation_admission.SimulationAdmission,
        "_prepare_solver_replacement",
        lambda *_args, **_kwargs: (
            events.extend(("candidate-configure", "candidate-seeds")) or (candidate, ())
        ),
    )
    monkeypatch.setattr(
        output_publication,
        "update_outputs",
        lambda actual_scene, owner: events.append(("outputs", actual_scene, owner)),
    )
    applied = []
    monkeypatch.setattr(
        _pending_module(),
        "capture_applied_state",
        lambda actual_scene, owner, **kwargs: applied.append(
            (actual_scene, owner, kwargs)
        ),
    )
    depsgraph = object()
    scene = SimpleNamespace(
        frame_start=3,
        fluidsim=SimpleNamespace(
            flip_ratio=0.2,
            max_substeps=3,
            snippets=[],
            status="",
            gravity=(0.0, 0.0, -4.0),
            use_scene_gravity=False,
        ),
        use_gravity=False,
        gravity=(0.0, 0.0, -9.81),
    )
    sess.scene_identity = id(scene)
    running_settings = solver.settings

    sess.reset(scene, depsgraph=depsgraph)

    assert preflight_calls == [
        {
            "depsgraph": depsgraph,
            "runtime_capacity": 4096,
            "operation": "RESET",
            # B53: Reset keeps the running solver's allocation.
            "applied_allocation": running_settings,
        }
    ]
    assert "candidate-configure" in events
    assert "candidate-seeds" in events
    assert "old-release" in events
    assert sess.solver is candidate
    assert sess.solver.settings.flip_ratio == 0.2
    assert sess.solver.settings.max_substeps == 3
    assert any(event[0] == "outputs" for event in events if isinstance(event, tuple))
    assert sess.start_frame == 3
    assert sess.cache_written_start is None
    assert sess.cache_written_end is None
    assert sess.cache_settings_records == {}
    assert sess.last_frame == -1
    assert sess.frame_stats == []
    assert scene.fluidsim.status == "Simulation reset"
    assert snapshot.release_calls == 1
    assert applied == [(scene, sess, {"reset_only": True})]


def test_live_reconcile_is_bounded_after_registry_warmup(monkeypatch):
    _install_bpy_stub(monkeypatch)
    bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    settings = SimpleNamespace(flip_ratio=0.9, cfl=1.0)
    sess = bridge.session()
    sess.solver = SimpleNamespace(settings=settings)
    scene = SimpleNamespace(
        fluidsim=split_settings(full_settings(flip_ratio=0.2, cfl=2.0)),
        use_gravity=False,
        gravity=(0.0, 0.0, -9.81),
    )
    sess.scene_identity = id(scene)
    assert _pending_module()._apply_realtime_solver_settings(scene, sess)

    started = time.perf_counter()
    for _ in range(500):
        assert _pending_module()._apply_realtime_solver_settings(scene, sess)
    elapsed = time.perf_counter() - started

    assert elapsed / 500 < 0.001


def test_live_property_lifecycle_initializes_once_and_updates_status(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    playback = _reload_module("fluidSim_warp_blender51.blender.playback")

    init_calls = []
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    sess = scene_bridge.session()
    sess.solver = None

    def fake_initialize(scene_arg):
        init_calls.append(scene_arg)
        sess.solver = object()
        sess.scene_identity = id(scene_arg)
        return sess

    monkeypatch.setattr(sess, "initialize", fake_initialize)

    playback.set_live_enabled(scene, True)
    playback.set_live_enabled(scene, True)
    playback.set_live_enabled(scene, False)

    assert init_calls == [scene]
    assert sess.active
    assert scene.fluidsim.status == "Live simulation disabled"


def test_live_property_callback_toggles_playback_directly(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")

    calls = []
    scene = SimpleNamespace()
    fake_playback = SimpleNamespace(
        set_live_enabled=lambda scene, enabled: calls.append((scene, enabled))
    )
    import fluidSim_warp_blender51.blender as blender_pkg

    monkeypatch.setattr(blender_pkg, "playback", fake_playback, raising=False)

    properties._on_live_changed(
        SimpleNamespace(live=True, status=""), SimpleNamespace(scene=scene)
    )

    assert calls == [(scene, True)]


def test_playback_set_live_enabled_updates_status(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    playback = _reload_module("fluidSim_warp_blender51.blender.playback")
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    sess = scene_bridge.session()

    def fake_initialize(_scene):
        sess.solver = object()
        return sess

    monkeypatch.setattr(sess, "initialize", fake_initialize)

    playback.set_live_enabled(scene, True)
    assert scene.fluidsim.status == "Live simulation enabled - press play"

    playback.set_live_enabled(scene, False)
    assert scene.fluidsim.status == "Live simulation disabled"


def test_frame_change_solver_error_disables_live_and_releases_session(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    playback = _reload_module("fluidSim_warp_blender51.blender.playback")
    scene = SimpleNamespace(
        frame_current=2,
        fluidsim=SimpleNamespace(
            live=True,
            cache_playback_enabled=False,
            status="",
        ),
    )
    sess = scene_bridge.session()
    sess.solver = object()
    sess.scene_identity = id(scene)
    sess.start_frame = 1
    sess.last_frame = 1

    monkeypatch.setattr(sess, "sync_scene", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        sess,
        "step",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("boom")),
    )

    playback._on_frame_change(scene, depsgraph=object())

    assert scene.fluidsim.live is False
    assert scene_bridge.session().active is False
    assert scene_bridge.current_error(scene) == "RuntimeError('boom')"
    assert scene.fluidsim.status == "Solver error: boom"


def test_runtime_warp_probe_is_cached_until_explicit_refresh(monkeypatch):
    _install_bpy_stub(monkeypatch)
    runtime = _reload_module("fluidSim_warp_blender51.runtime.warp_runtime")
    calls = []
    fake_warp = SimpleNamespace(
        init=lambda: calls.append("init"),
        get_devices=lambda: [
            SimpleNamespace(
                alias="cuda:3",
                name="Test GPU",
                total_memory=8 * 1024**3,
                is_cuda=True,
            )
        ],
        __version__="1.17.0",
        __file__="warp/__init__.py",
    )
    monkeypatch.setattr(runtime, "_import_warp", lambda: fake_warp)
    runtime._cached_probe.cache_clear()

    first = runtime.probe_runtime()
    second = runtime.probe_runtime()
    assert first is second
    assert first.available
    assert first.cuda_devices[0].alias == "cuda:3"
    assert calls == ["init"]

    runtime.probe_runtime(force=True)
    assert calls == ["init", "init"]


def test_runtime_warp_probe_accepts_certified_bundled_runtime(monkeypatch):
    _install_bpy_stub(monkeypatch)
    runtime = _reload_module("fluidSim_warp_blender51.runtime.warp_runtime")
    fake_warp = SimpleNamespace(
        init=lambda: None,
        get_devices=lambda: [
            SimpleNamespace(
                alias="cuda:0",
                name="Test GPU",
                total_memory=8 * 1024**3,
                is_cuda=True,
            )
        ],
        __version__="1.17.0",
        __file__="warp/__init__.py",
    )
    monkeypatch.setattr(runtime, "_import_warp", lambda: fake_warp)
    runtime._cached_probe.cache_clear()

    probe = runtime.probe_runtime()

    assert probe.available
    assert probe.warp_version == "1.17.0"
    assert "Detected" in probe.message


@pytest.mark.parametrize("version", ["1.12.1", "1.16.1", "2.0.0", "unknown"])
def test_runtime_warp_probe_rejects_unsupported_versions(
    monkeypatch,
    version,
):
    _install_bpy_stub(monkeypatch)
    runtime = _reload_module("fluidSim_warp_blender51.runtime.warp_runtime")
    fake_warp = SimpleNamespace(
        init=lambda: None,
        get_devices=lambda: [
            SimpleNamespace(
                alias="cuda:0",
                name="Test GPU",
                total_memory=8 * 1024**3,
                is_cuda=True,
            )
        ],
        __version__=version,
        __file__="warp/__init__.py",
    )
    monkeypatch.setattr(runtime, "_import_warp", lambda: fake_warp)
    runtime._cached_probe.cache_clear()

    probe = runtime.probe_runtime()

    assert not probe.available
    assert "requires NVIDIA Warp 1.17.0 or newer 1.x" in probe.message


def test_addon_unregister_releases_runtime_handlers(monkeypatch):
    fake_bpy = _install_bpy_stub(monkeypatch)
    fake_bpy.app = SimpleNamespace(
        handlers=SimpleNamespace(
            frame_change_post=[],
            render_pre=[],
            render_post=[],
        )
    )
    addon = _reload_module("fluidSim_warp_blender51")
    _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    pending_settings = _reload_module(
        "fluidSim_warp_blender51.blender.pending_settings"
    )
    playback = _reload_module("fluidSim_warp_blender51.blender.playback")
    render = _reload_module("fluidSim_warp_blender51.blender.render")
    viewport_overlay = _reload_module(
        "fluidSim_warp_blender51.blender.viewport_overlay"
    )
    cuda_reduction = _reload_module(
        "fluidSim_warp_blender51.sim.cuda_reduction"
    )
    operators = _reload_module("fluidSim_warp_blender51.operators")
    panels = _reload_module("fluidSim_warp_blender51.panels")
    preferences = _reload_module("fluidSim_warp_blender51.preferences")
    properties = _reload_module("fluidSim_warp_blender51.properties")

    calls = []
    monkeypatch.setattr(
        viewport_overlay, "unregister_overlay", lambda: calls.append("viewport")
    )
    monkeypatch.setattr(render, "unregister_handlers", lambda: calls.append("render"))
    monkeypatch.setattr(
        playback, "unregister_handlers", lambda: calls.append("playback")
    )
    monkeypatch.setattr(
        cuda_reduction,
        "reset_cuda_module_cache",
        lambda: calls.append("cuda"),
    )
    monkeypatch.setattr(
        pending_settings, "unregister_handlers", lambda: calls.append("pending")
    )
    monkeypatch.setattr(panels, "unregister", lambda: calls.append("panels"))
    monkeypatch.setattr(operators, "unregister", lambda: calls.append("operators"))
    monkeypatch.setattr(preferences, "unregister", lambda: calls.append("preferences"))
    monkeypatch.setattr(properties, "unregister", lambda: calls.append("properties"))

    addon.unregister()

    assert calls == [
        "viewport",
        "render",
        "pending",
        "playback",
        "cuda",
        "panels",
        "operators",
        "preferences",
        "properties",
    ]


def test_surface_refresh_updates_active_solver_and_output(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")

    output_calls = []
    surface_calls = []
    fake_viewport = SimpleNamespace(
        prepare_outputs=lambda scene: None,
        update_outputs=lambda scene, sess, **kwargs: output_calls.append(
            (scene, sess, kwargs)
        ),
    )
    import fluidSim_warp_blender51.blender.output_publication as output_publication

    monkeypatch.setattr(
        output_publication, "prepare_outputs", fake_viewport.prepare_outputs
    )
    monkeypatch.setattr(
        output_publication, "update_outputs", fake_viewport.update_outputs
    )
    solver = SimpleNamespace(
        settings=SimpleNamespace(),
        rebuild_surface=lambda: surface_calls.append("rebuilt"),
    )
    sess = scene_bridge.session()
    sess.solver = solver
    fs = SimpleNamespace(
        surface_enabled=False,
        particle_radius_scale=2.0,
        surface_splat_radius=2,
        surface_resolution_mode="MULTIPLIER",
        surface_resolution_multiplier=2.0,
        surface_voxel_size=0.0,
        surface_leaf_capacity_scale=8.0,
        surface_max_dense_dim=512,
        surface_update_cadence="FRAME",
        live_surface_publish_cadence=4,
        surface_build_lowres_sdf=True,
        surface_filter_type="BOX",
        surface_filter_iterations=1,
        surface_filter_strength=0.7,
        surface_dilate_iterations=1,
        surface_dilate_strength=0.2,
        surface_erode_iterations=4,
        surface_erode_strength=0.45,
        surface_smooth_type="MEAN_CURVATURE_FLOW",
        surface_smooth_iterations=3,
        surface_smooth_strength=0.6,
        surface_detail_enabled=True,
        surface_detail_neighbor_radius=2.5,
        surface_detail_max_stretch=3.0,
        surface_detail_flatten=0.25,
        surface_smooth_preserve_splashes=0.8,
        surface_waves_enabled=True,
        surface_waves_detail=0.4,
        surface_waves_strength=2.0,
        surface_waves_damping=3.0,
        surface_sheet_detail_enabled=True,
        surface_sheet_detail_split=12,
        surface_sheet_detail_thin=0.4,
        surface_sheet_detail_max_age=3.0,
        status="",
    )
    scene = SimpleNamespace(fluidsim=split_settings(fs))
    sess.scene_identity = id(scene)

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.SURFACE)

    assert solver.settings.surface_enabled is False
    assert solver.settings.particle_radius_scale == 2.0
    assert solver.settings.surface_dilate_iterations == 1
    assert solver.settings.surface_dilate_strength == 0.2
    assert solver.settings.surface_erode_iterations == 4
    assert solver.settings.surface_erode_strength == 0.45
    assert solver.settings.surface_smooth_type.name == "MEAN_CURVATURE_FLOW"
    assert solver.settings.surface_smooth_iterations == 3
    assert solver.settings.surface_smooth_strength == 0.6
    assert solver.settings.surface_detail_enabled is True
    assert solver.settings.surface_detail_max_stretch == 3.0
    assert solver.settings.surface_smooth_preserve_splashes == 0.8
    assert solver.settings.surface_waves_enabled is True
    assert solver.settings.surface_waves_detail == 0.4
    assert solver.settings.surface_waves_strength == 2.0
    assert solver.settings.surface_waves_damping == 3.0
    assert solver.settings.surface_sheet_detail_enabled is True
    assert solver.settings.surface_sheet_detail_split == 12
    assert solver.settings.surface_sheet_detail_thin == 0.4
    assert solver.settings.surface_sheet_detail_max_age == 3.0
    assert surface_calls == ["rebuilt"]
    assert output_calls == [(scene, sess, {"force_surface": True})]


def test_whitewater_refresh_updates_active_solver_and_output(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")

    output_calls = []
    fake_viewport = SimpleNamespace(
        prepare_outputs=lambda scene: None,
        update_outputs=lambda scene, sess: output_calls.append((scene, sess)),
    )
    import fluidSim_warp_blender51.blender.output_publication as output_publication

    monkeypatch.setattr(
        output_publication, "prepare_outputs", fake_viewport.prepare_outputs
    )
    monkeypatch.setattr(
        output_publication, "update_outputs", fake_viewport.update_outputs
    )
    solver = SimpleNamespace(settings=SimpleNamespace(whitewater_enabled=True))
    sess = scene_bridge.session()
    sess.solver = solver
    scene = SimpleNamespace(
        fluidsim=split_settings(SimpleNamespace(whitewater_enabled=False, status=""))
    )
    sess.scene_identity = id(scene)

    _pending_module().request_scene_update(
        scene, _pending_module().SceneUpdate.WHITEWATER
    )

    assert solver.settings.whitewater_enabled is False
    assert output_calls == [(scene, sess)]


def test_output_refresh_updates_existing_outputs_without_active_solver(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")

    refresh_calls = []
    fake_viewport = SimpleNamespace(
        refresh_existing_output_settings=lambda scene: refresh_calls.append(scene)
    )
    import fluidSim_warp_blender51.blender.output_publication as output_publication

    monkeypatch.setattr(
        output_publication,
        "refresh_existing_output_settings",
        fake_viewport.refresh_existing_output_settings,
    )
    scene_bridge.session().solver = None
    scene = SimpleNamespace(fluidsim=SimpleNamespace(
        status="", cache_playback_enabled=False))

    _pending_module().request_scene_update(scene, _pending_module().SceneUpdate.OUTPUT)

    assert refresh_calls == [scene]
    assert scene.fluidsim.status == "Viewport display settings changed"


def test_clear_error_operator_resets_session_and_scene_error(monkeypatch):
    _install_bpy_stub(monkeypatch)
    scene_bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    operators = _reload_module("fluidSim_warp_blender51.operators")

    class _Scene(dict):
        pass

    scene = _Scene()
    scene.fluidsim = SimpleNamespace(status="Solver error: boom")
    scene_bridge.session().solver = object()
    scene_bridge.set_error(scene, "boom")
    assert scene_bridge.current_error(scene) == "boom"

    result = operators.FLUIDSIM_OT_clear_error().execute(SimpleNamespace(scene=scene))

    assert result == {"FINISHED"}
    assert scene_bridge.current_error(scene) == ""
    assert scene.fluidsim.status == "Solver ready"


def test_modal_bake_registers_and_clears_deep_production_ownership(
    monkeypatch, tmp_path
):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    from fluidSim_warp_blender51.blender import production_bake

    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(
            cache_path=str(tmp_path / "cache"),
            checkpoint_interval=1,
            cache_compress=False,
            bake_start=1,
            bake_end=2,
            bake_status="IDLE",
            bake_progress=0.0,
            bake_message="",
            status="",
        )
    )
    window_manager = SimpleNamespace(
        event_timer_add=lambda *_args, **_kwargs: object(),
        event_timer_remove=lambda _timer: None,
        modal_handler_add=lambda _operator: None,
    )
    context = SimpleNamespace(
        scene=scene, window_manager=window_manager, window=object()
    )
    production_bake.clear_active_bake(scene)
    operator = operators.FLUIDSIM_OT_bake_start()
    operator.restart_existing = False

    assert operator.execute(context) == {"RUNNING_MODAL"}
    controller = production_bake.active_bake(scene)
    assert controller is operator._run.controller
    assert production_bake.cache_path_is_active(tmp_path / "cache")

    controller.status = production_bake.BakeStatus.COMPLETE
    controller.message = "Production bake complete"
    assert operator._finish(context) == {"FINISHED"}
    assert production_bake.active_bake(scene) is None


def test_solver_mutation_operators_are_disabled_during_production_bake(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    from fluidSim_warp_blender51.blender import production_bake

    scene = SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    context = SimpleNamespace(scene=scene)
    operators._operator_runtime._bridge().session().solver = object()
    controller = SimpleNamespace(status=production_bake.BakeStatus.RUNNING)
    production_bake.register_active_bake(scene, controller)
    monkeypatch.setattr(operators._operator_runtime, "_runtime_poll", lambda _cls: True)
    try:
        for operator_type in (
            operators.FLUIDSIM_OT_initialize,
            operators.FLUIDSIM_OT_release,
            operators.FLUIDSIM_OT_reset,
            operators.FLUIDSIM_OT_step,
            operators.FLUIDSIM_OT_toggle_live,
        ):
            assert operator_type.poll(context) is False, operator_type.__name__
    finally:
        production_bake.clear_active_bake(scene, controller)


def test_cache_playback_operators_arm_and_stop_timeline_mode(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(
            live=False,
            cache_playback_enabled=False,
            status="Idle",
        )
    )
    context = SimpleNamespace(scene=scene)
    from fluidSim_warp_blender51.blender import playback
    session = SimpleNamespace(active=False, release=lambda scene: None)
    monkeypatch.setattr(playback, "_bridge", lambda: SimpleNamespace(session=lambda: session))

    assert operators.FLUIDSIM_OT_cache_playback_start().execute(context) == {"FINISHED"}
    assert scene.fluidsim.cache_playback_enabled is True
    assert scene.fluidsim.live is True
    assert scene.fluidsim.status == "Cache Playback ready - press Timeline Play"

    assert operators.FLUIDSIM_OT_cache_playback_stop().execute(context) == {"FINISHED"}
    assert scene.fluidsim.cache_playback_enabled is False
    assert scene.fluidsim.live is False
    assert scene.fluidsim.status == "Cache Playback stopped"


def _phase1_object(role, **overrides):
    values = dict(
        role=role,
        enabled=True,
        geometry_mode="ANALYTIC",
        shape="BOX",
        mesh_object=None,
        mesh_evaluation_mode="FIRST_SIM_FRAME",
        mesh_surface_thickness=0.0,
        sink_region_mode="SOLID",
        mesh_error="",
        emission_mode="CONTINUOUS_INFLOW",
        emit_rate=8.0,
        initial_velocity=(0.0, 0.0, 0.0),
        use_object_velocity=True,
        temperature=0.0,
        viscosity=0.0,
        density=1.0,
        use_lifespan=False,
        life_min=2.0,
        life_max=4.0,
        force_type="OFF",
        force_strength=1.0,
        force_direction=(0.0, 0.0, 1.0),
        collider_friction=0.0,
        collider_restitution=0.0,
        transfer_velocity=True,
    )
    values.update(overrides)
    return SimpleNamespace(
        name=f"{role.title()} Object",
        type="MESH",
        fluidsim=SimpleNamespace(**values),
        display_type="TEXTURED",
        hide_render=False,
    )


def test_phase1_tag_operator_supports_force_and_has_disabled_state(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    obj = _phase1_object("NONE")
    op = operators.FLUIDSIM_OT_tag_object()
    op.role = "FORCE"
    context = SimpleNamespace(selected_objects=[obj])

    assert operators.FLUIDSIM_OT_tag_object.poll(context)
    assert op.execute(context) == {"FINISHED"}
    assert obj.fluidsim.role == "FORCE"
    assert obj.display_type == "WIRE"
    assert obj.hide_render is True
    assert not operators.FLUIDSIM_OT_tag_object.poll(
        SimpleNamespace(selected_objects=[])
    )
    assert (
        "Select at least one object" in operators.FLUIDSIM_OT_tag_object._poll_message
    )


class _TaggedObject(SimpleNamespace):
    """Object stand-in carrying ID properties (``obj.get``) like a real ID."""

    def __init__(self, tags=None, **attrs):
        super().__init__(**attrs)
        self._tags = dict(tags or {})

    def get(self, key, default=None):
        return self._tags.get(key, default)


def _phase1_tagged(role, tags):
    plain = _phase1_object(role)
    return _TaggedObject(
        tags,
        name=plain.name,
        type=plain.type,
        fluidsim=plain.fluidsim,
        display_type=plain.display_type,
        hide_render=plain.hide_render,
    )


@pytest.mark.parametrize("role", ["SOURCE", "SINK", "COLLIDER", "FORCE", "FIELD"])
def test_batch_role_tag_skips_the_domain_and_fluidsim_outputs(monkeypatch, role):
    """B70: Set Selected as ... must never turn the domain or an output into an input."""
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    liquid = _phase1_object("NONE")
    domain = _phase1_object("NONE")
    domain.display_type = "WIRE"
    domain.hide_render = True
    wizard_domain = _phase1_tagged("NONE", {"fluidsim_kind": "DOMAIN"})
    output = _phase1_tagged("NONE", {"fluidsim_output_kind": "FluidSim Surface"})
    scene = SimpleNamespace(fluidsim=SimpleNamespace(domain_object=domain))
    context = SimpleNamespace(
        scene=scene, selected_objects=[liquid, domain, wizard_domain, output]
    )
    op = operators.FLUIDSIM_OT_tag_object()
    op.role = role

    assert op.execute(context) == {"FINISHED"}
    assert liquid.fluidsim.role == role
    for reserved in (domain, wizard_domain, output):
        assert reserved.fluidsim.role == "NONE"
    assert (domain.display_type, domain.hide_render) == ("WIRE", True)

    only_reserved = SimpleNamespace(scene=scene, selected_objects=[domain, output])
    assert op.execute(only_reserved) == {"CANCELLED"}
    assert domain.fluidsim.role == "NONE" and output.fluidsim.role == "NONE"


def test_clearing_a_stray_role_on_the_domain_keeps_its_presentation(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    domain = _phase1_object("SOURCE")
    domain.display_type = "WIRE"
    domain.hide_render = True
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(domain_object=domain)),
        selected_objects=[domain],
    )
    op = operators.FLUIDSIM_OT_tag_object()
    op.role = "NONE"

    assert op.execute(context) == {"FINISHED"}
    assert domain.fluidsim.role == "NONE"
    assert (domain.display_type, domain.hide_render) == ("WIRE", True)


def test_phase3_aggregate_emission_is_not_broadcast_as_per_source_truth():
    from fluidSim_warp_blender51.blender.scene_inputs import SceneInputs

    def obj(pointer):
        pg = SimpleNamespace(
            role="SOURCE",
            source_mode="PARTICLES",
            enabled=True,
            source_status_code="",
            source_status_message="",
            source_status_severity="",
            source_status_emitted=0,
            source_status_capacity_limited=False,
        )
        return SimpleNamespace(fluidsim=pg, as_pointer=lambda: pointer)

    first, second = obj(1), obj(2)
    inputs = SceneInputs()
    inputs.update_source_status(
        SimpleNamespace(objects=[first, second]),
        (),
        {"emitted": 12, "capacity_limited": True},
    )
    assert first.fluidsim.source_status_emitted == 0
    assert second.fluidsim.source_status_emitted == 0
    second.fluidsim.enabled = False
    inputs.update_source_status(
        SimpleNamespace(objects=[first, second]),
        (),
        {"emitted": 12, "capacity_limited": True},
    )
    assert first.fluidsim.source_status_emitted == 12
    assert first.fluidsim.source_status_capacity_limited is True


def test_phase1_point_injection_poll_is_truthful(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    sess = SimpleNamespace(active=True)
    monkeypatch.setattr(
        operators._operator_runtime,
        "_bridge",
        lambda: SimpleNamespace(session=lambda: sess),
    )

    mesh = SimpleNamespace(type="MESH", particle_systems=[])
    assert operators.FLUIDSIM_OT_inject_particles.poll(
        SimpleNamespace(active_object=mesh)
    )
    unsupported = SimpleNamespace(type="LIGHT", particle_systems=[])
    assert not operators.FLUIDSIM_OT_inject_particles.poll(
        SimpleNamespace(active_object=unsupported)
    )
    assert "mesh vertices" in operators.FLUIDSIM_OT_inject_particles._poll_message
    sess.active = False
    assert not operators.FLUIDSIM_OT_inject_particles.poll(
        SimpleNamespace(active_object=mesh)
    )
    assert (
        "Initialize the solver" in operators.FLUIDSIM_OT_inject_particles._poll_message
    )


def test_phase1_point_injection_capacity_refusal_is_recoverable_cancel(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    from fluidSim_warp_blender51.blender import output_publication, sources

    result = SimpleNamespace(
        admitted=False,
        emitted=0,
        required=5,
        available=4,
        capacity_limited=True,
        total=1,
    )
    solver = SimpleNamespace(sourcing=SimpleNamespace(last_injection_result=result))
    sess = SimpleNamespace(active=True, solver=solver, owns_scene=lambda _scene: True)
    fatal_errors = []
    bridge = SimpleNamespace(
        session=lambda: sess, set_error=lambda *_args: fatal_errors.append(_args)
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    monkeypatch.setattr(sources, "inject_object_particles", lambda *_args: 0)
    viewport_updates = []
    monkeypatch.setattr(
        output_publication,
        "update_outputs",
        lambda *_args: viewport_updates.append(_args),
    )

    reports = []
    op = operators.FLUIDSIM_OT_inject_particles()
    op.report = lambda level, message: reports.append((level, message))
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status="Solver ready"))
    obj = SimpleNamespace(name="Seed", type="MESH", particle_systems=[])

    assert op.execute(SimpleNamespace(scene=scene, active_object=obj)) == {"CANCELLED"}
    assert not viewport_updates
    assert not fatal_errors
    assert scene.fluidsim.status == "Solver ready"
    assert "5 slots" in reports[-1][1]
    assert "4" in reports[-1][1]
    assert "Max Particles" in reports[-1][1]


def test_phase1_empty_point_injection_clears_refusal_and_finishes(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    from fluidSim_warp_blender51.blender import output_publication, sources

    sourcing_state = SimpleNamespace(
        last_injection_result=SimpleNamespace(admitted=False, required=5, available=4)
    )

    class Solver:
        sourcing = sourcing_state

        def inject_particle_packets_exact(self, packets):
            assert tuple(packets) == ()
            result = SimpleNamespace(
                admitted=True,
                emitted=0,
                required=0,
                available=4,
                capacity_limited=False,
                total=0,
            )
            self.sourcing.last_injection_result = result
            return result

    sess = SimpleNamespace(active=True, solver=Solver(), owns_scene=lambda _scene: True)
    monkeypatch.setattr(
        operators._operator_runtime,
        "_bridge",
        lambda: SimpleNamespace(session=lambda: sess),
    )
    monkeypatch.setattr(sources, "prepare_object_particles", lambda *_args: None)
    viewport_updates = []
    monkeypatch.setattr(
        output_publication,
        "update_outputs",
        lambda *_args: viewport_updates.append(_args),
    )

    reports = []
    op = operators.FLUIDSIM_OT_inject_particles()
    op.report = lambda level, message: reports.append((level, message))
    scene = SimpleNamespace(fluidsim=SimpleNamespace(status="Solver ready"))
    obj = SimpleNamespace(name="Empty", type="MESH", particle_systems=[])

    assert op.execute(SimpleNamespace(scene=scene, active_object=obj)) == {"FINISHED"}
    assert len(viewport_updates) == 1
    assert reports[-1][0] == {"INFO"}
    assert "Injected 0 particles" in reports[-1][1]


def test_inject_and_export_frame_refuse_a_solver_owned_by_another_scene(monkeypatch):
    """Review finding (c): Inject Active Object injected into, and published
    from, another scene's solver; Export Current Frame exported it."""
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    from fluidSim_warp_blender51.blender import output_publication, sources
    from fluidSim_warp_blender51.io import export as export_mod

    owner = SimpleNamespace(fluidsim=SimpleNamespace(status="Solver ready"))
    other = SimpleNamespace(fluidsim=SimpleNamespace(status=""))
    sess = SimpleNamespace(active=True, solver=object(),
                           owns_scene=lambda scene: scene is owner)
    monkeypatch.setattr(
        operators._operator_runtime, "_bridge",
        lambda: SimpleNamespace(session=lambda: sess, set_error=lambda *_a: None))
    touched = []
    monkeypatch.setattr(sources, "inject_object_particles",
                        lambda *_args: touched.append("inject") or 0)
    monkeypatch.setattr(output_publication, "update_outputs",
                        lambda *_args: touched.append("publish"))
    monkeypatch.setattr(export_mod, "export_frame",
                        lambda *_args: touched.append("export") or [])
    obj = SimpleNamespace(name="Seed", type="MESH", particle_systems=[])
    context = SimpleNamespace(scene=other, active_object=obj)

    for operator_cls in (operators.FLUIDSIM_OT_inject_particles,
                         operators.FLUIDSIM_OT_export_frame):
        reports = []
        op = operator_cls()
        op.filepath = "//frame"
        op.report = lambda level, message, reports=reports: reports.append(
            (level, message))
        assert op.execute(context) == {"CANCELLED"}, operator_cls.__name__
        assert "Initialize this scene first" in reports[-1][1]
    assert touched == []
    assert sess.owns_scene(owner)


def test_single_output_removal_requires_owned_stable_identity(monkeypatch):
    _install_bpy_stub(monkeypatch)
    output_publication = _reload_module(
        "fluidSim_warp_blender51.blender.output_publication"
    )
    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)

    class Output:
        def __init__(self, *, owned=True):
            self._values = {
                output_publication.OUTPUT_TAG: output_publication.SURFACE_NAME,
                "fluidsim_owned": owned,
            }

        def get(self, name, default=None):
            return self._values.get(name, default)

    owned = Output()
    removed = []
    monkeypatch.setattr(
        output_publication, "output_object", lambda _scene, _kind: owned
    )
    monkeypatch.setattr(output_publication, "_remove_output_object", removed.append)

    with pytest.raises(ValueError, match="unsupported FluidSim output kind"):
        output_publication.remove_output(object(), "user-object")
    with pytest.raises(RuntimeError, match="identity changed"):
        output_publication.remove_output(
            object(),
            output_publication.SURFACE_NAME,
            expected_object=Output(),
        )

    unowned = Output(owned=False)
    monkeypatch.setattr(
        output_publication, "output_object", lambda _scene, _kind: unowned
    )
    with pytest.raises(RuntimeError, match="not owned by FluidSim"):
        output_publication.remove_output(
            object(),
            output_publication.SURFACE_NAME,
            expected_object=unowned,
        )

    monkeypatch.setattr(
        output_publication, "output_object", lambda _scene, _kind: owned
    )
    assert (
        output_publication.remove_output(
            object(),
            output_publication.SURFACE_NAME,
            expected_object=owned,
        )
        is True
    )
    assert removed == [owned]


def test_contextual_domain_actions_revalidate_object_role_and_identity(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")

    domain = SimpleNamespace(
        name="Domain", type="MESH", fluidsim=SimpleNamespace(role="NONE")
    )
    settings = SimpleNamespace(domain_object=None, status="")
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=settings),
        active_object=domain,
        object=domain,
    )

    assert operators.FLUIDSIM_OT_use_active_as_domain.poll(context)
    assign = operators.FLUIDSIM_OT_use_active_as_domain()
    assert assign.execute(context) == {"FINISHED"}
    assert settings.domain_object is domain

    assert operators.FLUIDSIM_OT_clear_domain_assignment.poll(context)
    clear = operators.FLUIDSIM_OT_clear_domain_assignment()
    assert clear.execute(context) == {"FINISHED"}
    assert settings.domain_object is None

    domain.fluidsim.role = "SOURCE"
    assert not operators.FLUIDSIM_OT_use_active_as_domain.poll(context)
    assert "Clear the object's FluidSim input role" in (
        operators.FLUIDSIM_OT_use_active_as_domain._poll_message
    )


def _draw_launcher(
    monkeypatch,
    *,
    state_id="IDLE",
    label="Idle",
    owns_scene=False,
    runtime_ready=True,
    playing=False,
    session_active=False,
    pending_action="NONE",
):
    """Draw the pinned status/transport strip against doubles for its inputs."""
    _install_bpy_stub(monkeypatch)
    panels = _reload_module("fluidSim_warp_blender51.panels")
    scene_bridge = importlib.import_module("fluidSim_warp_blender51.blender.scene_bridge")
    monkeypatch.setattr(
        panels,
        "activity_ui_state",
        lambda _scene: {
            "id": state_id,
            "label": label,
            "icon": "INFO",
            "owns_scene": owns_scene,
        },
    )
    monkeypatch.setattr(
        panels,
        "pending_ui_state",
        lambda _scene: {"action": pending_action, "summary": "Edits pending"},
    )
    monkeypatch.setattr(panels, "probe_runtime", lambda: None)
    monkeypatch.setattr(panels, "configured_device", lambda: "cuda:0")
    monkeypatch.setattr(
        panels,
        "runtime_status_for_device",
        lambda _device, probe=None: (runtime_ready, "CUDA ready" if runtime_ready else "no CUDA"),
    )
    monkeypatch.setattr(
        scene_bridge, "session", lambda: SimpleNamespace(
            active=session_active, current_error=lambda _scene: "")
    )
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(live=playing)),
        screen=SimpleNamespace(is_animation_playing=playing),
    )
    panel = panels.FLUIDSIM_PT_viewport_status()
    panel.layout = _Layout()
    panel.draw(context)
    return panels, panel.layout


def _operator(layout, operator_id):
    return next(op for op in layout.operators if op["id"] == operator_id)


def test_viewport_launcher_is_a_pinned_status_strip_not_a_settings_shelf(monkeypatch):
    """The sidebar top is status + transport; every setting lives in a stage.

    The old Live Tuning child shelf and the "Open FluidSim Scene Properties"
    jump are gone: flip_ratio and particle_display_fraction are Simulate / Look
    stage controls, so the strip must not bind a single property.
    """
    panels, layout = _draw_launcher(monkeypatch)
    assert panels.FLUIDSIM_PT_viewport_status in panels.CLASSES
    launcher = panels.FLUIDSIM_PT_viewport_status
    assert launcher.bl_space_type == "VIEW_3D"
    assert launcher.bl_region_type == "UI"
    assert launcher.bl_category == "FluidSim"
    assert not getattr(launcher, "bl_parent_id", "")

    assert not layout.props, "the strip is transport and status only"
    assert "fluidsim.open_scene_properties" not in {op["id"] for op in layout.operators}
    assert importlib.util.find_spec("fluidSim_warp_blender51.blender.ui_view3d") is None

    texts = [label["text"] for label in layout.labels]
    assert "Idle" in texts
    assert "No simulation loaded; Play starts one." in texts
    play = _operator(layout, "screen.animation_play")
    assert play["text"] == "Play"
    assert play["enabled"] is True
    assert "fluidsim.preview_start" not in {op["id"] for op in layout.operators}
    assert "fluidsim.restart_simulation" not in {op["id"] for op in layout.operators}


def test_activity_ui_state_reports_playing_from_the_scene_window(monkeypatch):
    """B79: the shared helper must pass timeline playback to the snapshot."""
    fake_bpy = _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")
    from fluidSim_warp_blender51.blender import production_bake

    monkeypatch.setattr(production_bake, "active_bake", lambda _scene: None)
    bridge = types.ModuleType("fluidSim_warp_blender51.blender.scene_bridge")
    bridge.session = lambda: SimpleNamespace(owns_scene=lambda _scene: True)
    monkeypatch.setitem(sys.modules, bridge.__name__, bridge)
    scene = SimpleNamespace(name="Scene", fluidsim=SimpleNamespace(
        bake_status="IDLE", cache_playback_enabled=False, live=True, status=""))
    other = SimpleNamespace(name="Other", fluidsim=scene.fluidsim)
    screen = SimpleNamespace(is_animation_playing=True)
    fake_bpy.context.window_manager = SimpleNamespace(windows=[
        SimpleNamespace(scene=scene, screen=screen)])

    assert ui_common.activity_ui_state(scene)["label"] == "Playing Live"
    assert ui_common.activity_ui_state(scene)["busy"] is True
    # A window playing another scene does not make this one "playing".
    assert ui_common.activity_ui_state(other)["label"] == "Live Ready"
    screen.is_animation_playing = False
    assert ui_common.activity_ui_state(scene)["label"] == "Live Ready"
    scene.fluidsim.cache_playback_enabled = True
    screen.is_animation_playing = True
    assert ui_common.activity_ui_state(scene)["label"] == "Playing Cache"


def test_profiling_drawer_shows_only_the_owning_scenes_timings(monkeypatch):
    """B79: the singleton session's profiler must not appear under another scene."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    owner = SimpleNamespace(name="Owner")
    other = SimpleNamespace(name="Other")
    profiler = SimpleNamespace(
        history=[1], summary=lambda last_n: {"compute_0": 3.0, "compute_1": 4.0})
    bridge = types.ModuleType("fluidSim_warp_blender51.blender.scene_bridge")
    bridge.session = lambda: SimpleNamespace(
        profiler=profiler, owns_scene=lambda scene: scene is owner)
    monkeypatch.setitem(sys.modules, bridge.__name__, bridge)
    monkeypatch.setattr(
        ui_scene, "_domain_owner",
        lambda _context: SimpleNamespace(profiling_enabled=True, profiling_sync=False))

    def labels(scene):
        layout = _draw_stage(
            ui_scene.FLUIDSIM_PT_diagnostics_profiling, SimpleNamespace(scene=scene))
        return [label["text"] for label in layout.labels]

    assert "Average phase times" in labels(owner)
    assert "Average phase times" not in labels(other)


def test_viewport_launcher_status_note_is_plain_language(monkeypatch):
    """`Solver not owned by this scene` was jargon; say what Play will do."""
    _panels, layout = _draw_launcher(monkeypatch, owns_scene=True, label="Live Ready")
    texts = [label["text"] for label in layout.labels]
    assert "Simulation loaded; Play continues it." in texts
    assert _operator(layout, "screen.animation_play")["text"] == "Play"
    assert _operator(layout, "fluidsim.restart_simulation")["text"] == "Restart Simulation"

    _panels, layout = _draw_launcher(monkeypatch, session_active=True)
    texts = [label["text"] for label in layout.labels]
    assert "Another scene is using the solver." in texts

    for note_free in ("PRODUCTION_BAKE", "CACHE_PLAYBACK"):
        _panels, layout = _draw_launcher(
            monkeypatch, state_id=note_free, label="Busy", owns_scene=True
        )
        assert [label["text"] for label in layout.labels if label["text"] != "Busy"] == [
            "CUDA ready"
        ], note_free

    for scenario in (
        {},
        {"owns_scene": True},
        {"session_active": True},
        {"state_id": "PRODUCTION_BAKE"},
    ):
        _panels, layout = _draw_launcher(monkeypatch, **scenario)
        assert not any("not owned" in label["text"] for label in layout.labels)


def test_viewport_launcher_play_is_never_gated_by_runtime_readiness(monkeypatch):
    # Timeline play (and cache playback) needs no GPU; live admission reports
    # its own failure in the status line instead of greying out Play.
    _panels, layout = _draw_launcher(monkeypatch, runtime_ready=False, owns_scene=True)
    op_ids = [op["id"] for op in layout.operators]
    assert "screen.animation_play" in op_ids
    assert "fluidsim.step" not in op_ids
    assert _operator(layout, "screen.animation_play")["enabled"] is True


def test_viewport_launcher_transport_follows_the_activity(monkeypatch):
    _panels, layout = _draw_launcher(monkeypatch, playing=True)
    pause = _operator(layout, "fluidsim.preview_pause")
    assert pause["text"] == "Pause"
    assert "screen.animation_play" not in {op["id"] for op in layout.operators}

    _panels, layout = _draw_launcher(
        monkeypatch, state_id="CACHE_PLAYBACK", label="Cache Playback Ready"
    )
    assert _operator(layout, "screen.animation_play")["text"] == "Play"
    assert "fluidsim.cache_preview_start" not in {op["id"] for op in layout.operators}
    assert "fluidsim.restart_simulation" not in {op["id"] for op in layout.operators}

    _panels, layout = _draw_launcher(
        monkeypatch, state_id="CACHE_PLAYBACK", label="Playing Cache", playing=True
    )
    assert _operator(layout, "fluidsim.preview_pause")["text"] == "Pause"

    _panels, layout = _draw_launcher(
        monkeypatch, state_id="PRODUCTION_BAKE", label="Baking", owns_scene=True
    )
    assert _operator(layout, "fluidsim.bake_cancel")["text"] == "Cancel Production Bake"
    assert "screen.animation_play" not in {op["id"] for op in layout.operators}


def test_viewport_launcher_offers_apply_changes_only_when_something_is_pending(monkeypatch):
    _panels, layout = _draw_launcher(monkeypatch)
    assert "fluidsim.apply_changes" not in {op["id"] for op in layout.operators}

    _panels, layout = _draw_launcher(monkeypatch, pending_action="REINIT")
    assert "fluidsim.apply_changes" in {op["id"] for op in layout.operators}
    assert any(label["text"] == "Edits pending" for label in layout.labels)


def _stage_context(
    *, with_domain=True, ui_mode="ADVANCED", scene_overrides=None, **domain_overrides
):
    """Scene/domain doubles carrying only each group's own fields."""
    domain_settings = SimpleNamespace(
        sample_type="FLIP",
        voxel_size=0.037,
        resolution_divisions=64,
        particles_per_voxel=8,
        max_particles=1_000_000,
        auto_grow_particles=False,
        topology_expand=False,
        open_boundaries=False,
        flip_ratio=0.97,
        viscosity_enabled=False,
        viscosity_from_particles=False,
        viscosity_constant=1.0,
        surface_tension_enabled=False,
        surface_tension_coefficient=0.07,
        use_scene_gravity=True,
        gravity=(0.0, 0.0, -9.81),
        surface_enabled=False,
        surface_smooth_iterations=1,
        whitewater_enabled=False,
        ww_emission_rate=1.0,
        export_attributes=False,
    )
    for name, value in domain_overrides.items():
        setattr(domain_settings, name, value)
    scene_settings = SimpleNamespace(
        schema_version=1,
        ui_mode=ui_mode,
        quality="BALANCED",
        product_preset="NONE",
        active_preset_id="",
        domain_object=None,
        stat_step_ms=1.0,
        stat_substeps=2,
        stat_particles=3,
        stat_voxels=4,
        stat_cfl_clamped=0,
        liquid_view_mode="SURFACE_PARTICLES",
        particle_display_fraction=0.5,
        particle_display_scale=1.0,
        show_whitewater=True,
        show_overlay=True,
        liquid_display_mode="SURFACE",
        liquid_preview_enabled=False,
        liquid_preview_scale=0.5,
        liquid_preview_radius_multiplier=2.0,
        liquid_preview_absorption=(0.25, 0.6, 0.75),
        liquid_preview_whitewater=True,
        surface_material=None,
        particle_material=None,
        whitewater_material=None,
        cache_path="//cache",
        cache_compress=True,
        checkpoint_interval=10,
        cache_use_custom_range=False,
        cache_frame_start=1,
        cache_frame_end=250,
        bake_start=1,
        bake_end=250,
        bake_status="IDLE",
        bake_progress=0.0,
        bake_message="",
    )
    for name, value in (scene_overrides or {}).items():
        setattr(scene_settings, name, value)
    # The Look panel draws the two render flags the Render Outputs menu keeps in
    # step; a test that picks a menu value gets the flags that value implies.
    overrides = scene_overrides or {}
    mode = overrides.get("liquid_view_mode", "SURFACE")
    scene_settings.show_surface = overrides.get(
        "show_surface", mode in {"SURFACE", "SURFACE_PARTICLES"})
    scene_settings.show_particles = overrides.get(
        "show_particles", mode in {"PARTICLES", "SURFACE_PARTICLES"})
    scene_settings.view_surface = overrides.get("view_surface", scene_settings.show_surface)
    scene_settings.view_particles = overrides.get("view_particles", scene_settings.show_particles)
    domain_obj = SimpleNamespace(
        fluidsim=SimpleNamespace(role="NONE"),
        fluidsim_domain=domain_settings,
        get=lambda _key, default=None: default,
    )
    if with_domain:
        scene_settings.domain_object = domain_obj
    scene = SimpleNamespace(fluidsim=scene_settings)
    context = SimpleNamespace(scene=scene, object=domain_obj)
    return context, scene_settings, domain_settings


def _draw_stage(panel_cls, context):
    panel = panel_cls()
    panel.layout = _Layout()
    panel.draw(context)
    return panel.layout


def test_workflow_stage_panels_bind_each_control_to_its_owner(monkeypatch):
    """Setup/Simulate shelves edit the group the solver reads, not a stale copy."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")

    classes = ui_stages.STAGE_PANEL_CLASSES
    assert len({cls.bl_idname for cls in classes}) == len(classes)
    for cls in classes:
        assert cls.bl_space_type == "VIEW_3D"
        assert cls.bl_region_type == "UI"
        assert cls.bl_category == "FluidSim"
    assert ui_stages.FLUIDSIM_STAGE_PT_setup.bl_order < (
        ui_stages.FLUIDSIM_STAGE_PT_simulate.bl_order
    )

    context, scene_settings, domain_settings = _stage_context(
        viscosity_enabled=True,
        surface_tension_enabled=True,
        use_scene_gravity=False,
    )

    setup = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_setup, context)
    drawn = {call["name"]: call["data"] for call in setup.prop_calls}
    for name in ("ui_mode", "quality", "product_preset", "domain_object"):
        assert drawn[name] is scene_settings, name
    for name in ui_stages.SETUP_DOMAIN_PROPS:
        assert drawn[name] is domain_settings, name
    assert any(op["id"] == "fluidsim.apply_product_preset" for op in setup.operators)
    assert not any(op["id"] == "fluidsim.setup_scene" for op in setup.operators), (
        "guided setup is the empty-scene first step, not a standing button"
    )

    simulate = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_simulate, context)
    drawn = {call["name"]: call["data"] for call in simulate.prop_calls}
    assert set(drawn) == set(ui_stages.SIMULATE_PROPS)
    assert all(data is domain_settings for data in drawn.values())
    assert any(
        op["id"] == "fluidsim.open_scene_properties" for op in simulate.operators
    )


def test_workflow_stage_simulate_shows_transfer_switch_beside_flip_ratio(monkeypatch):
    """Transfer is switchable where FLIP Ratio lives; the ratio shows only for FLIP."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")

    for sample_type, ratio_shown in (("FLIP", True), ("APIC", False), ("PIC", False)):
        context, _scene, _domain = _stage_context(sample_type=sample_type)
        drawn = list(_draw_stage(ui_stages.FLUIDSIM_STAGE_PT_simulate, context).props)
        assert "sample_type" in drawn, sample_type
        assert ("flip_ratio" in drawn) is ratio_shown, sample_type
        if ratio_shown:
            assert drawn.index("sample_type") < drawn.index("flip_ratio")


def test_workflow_stage_simulate_hides_inactive_controls(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")

    context, _scene, _domain = _stage_context(sample_type="PIC")
    drawn = set(
        _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_simulate, context).props
    )
    assert drawn == {
        "sample_type",
        "viscosity_enabled",
        "surface_tension_enabled",
        "use_scene_gravity",
    }

    context, _scene, _domain = _stage_context(
        viscosity_enabled=True, viscosity_from_particles=True
    )
    drawn = set(
        _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_simulate, context).props
    )
    assert "viscosity_enabled" in drawn
    assert "viscosity_constant" not in drawn


def test_workflow_stages_without_a_domain_lead_with_guided_setup(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, _scene, _domain = _stage_context(with_domain=False)

    setup = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_setup, context)
    assert [op["id"] for op in setup.operators].count("fluidsim.setup_scene") == 2
    assert not set(ui_stages.SETUP_DOMAIN_PROPS) & set(setup.props)
    assert "domain_object" not in setup.props

    simulate = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_simulate, context)
    assert not simulate.props
    assert any("domain" in label["text"].lower() for label in simulate.labels)


def _collider_settings(body_type):
    return SimpleNamespace(
        role="COLLIDER", collider_friction=0.2, collider_restitution=0.0,
        collider_body_type=body_type, collider_dynamic=body_type == "DYNAMIC", transfer_velocity=True, collider_density=500.0,
        collider_drag=0.1, collider_initial_velocity=(0.0, 0.0, 0.0), allow_height_fill=False,
        collider_lock_axes=(False,) * 6)


def test_setup_stage_shows_the_active_colliders_rigid_body_controls(monkeypatch):
    """Selecting a collider shows its rigid-body settings in the 3D View sidebar."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    shelf = ui_stages.FLUIDSIM_STAGE_PT_setup_collider
    assert shelf.bl_parent_id == ui_stages.FLUIDSIM_STAGE_PT_setup.bl_idname
    assert shelf in ui_stages.STAGE_PANEL_CLASSES

    context, _scene, _domain = _stage_context()
    assert not shelf.poll(context)  # the domain is active, not a collider
    settings = _collider_settings("DYNAMIC")
    context.object = SimpleNamespace(name="Crate", fluidsim=settings)
    assert shelf.poll(context)

    layout = _draw_stage(shelf, context)
    drawn = {call["name"]: call["data"] for call in layout.prop_calls}
    assert set(drawn) == {
        "collider_friction", "collider_restitution", "collider_body_type",
        "collider_density", "collider_drag", "collider_initial_velocity",
        "collider_lock_axes",
    }
    assert all(owner is settings for owner in drawn.values())
    locks = [c["index"] for c in layout.prop_calls if c["name"] == "collider_lock_axes"]
    assert locks == [0, 1, 2, 3, 4, 5]
    assert {"text": "Crate", "icon": "OBJECT_DATA"} in layout.labels

    # An animated collider shows the surface controls without the rigid-body ones.
    context.object.fluidsim = _collider_settings("ANIMATED")
    animated = {call["name"] for call in _draw_stage(shelf, context).prop_calls}
    assert animated == {"collider_friction", "collider_restitution", "collider_body_type",
                        "transfer_velocity"}

    # A static collider never moves, so it has no velocity to transfer either.
    context.object.fluidsim = _collider_settings("STATIC")
    static = {call["name"] for call in _draw_stage(shelf, context).prop_calls}
    assert static == {"collider_friction", "collider_restitution", "collider_body_type"}


def test_workflow_stage_advanced_shelf_is_gated_by_ui_mode(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    shelf = ui_stages.FLUIDSIM_STAGE_PT_setup_advanced
    assert shelf.bl_parent_id == ui_stages.FLUIDSIM_STAGE_PT_setup.bl_idname
    assert "DEFAULT_CLOSED" in shelf.bl_options

    advanced, scene_settings, domain_settings = _stage_context()
    assert shelf.poll(advanced)
    basic, _scene, _domain = _stage_context(ui_mode="BASIC")
    assert not shelf.poll(basic)

    layout = _draw_stage(shelf, advanced)
    drawn = {call["name"]: call["data"] for call in layout.prop_calls}
    assert set(drawn) == {
        "max_particles",
        "auto_grow_particles",
        "topology_expand",
        "open_boundaries",
    }
    assert all(data is domain_settings for data in drawn.values())


_LOOK_SCENE_OWNED = {
    "view_surface",
    "view_particles",
    "show_surface",
    "show_particles",
    "particle_display_fraction",
    "particle_display_scale",
    "show_whitewater",
    "show_overlay",
    "liquid_display_mode",
    "liquid_preview_scale",
    "liquid_preview_radius_multiplier",
    "liquid_preview_absorption",
    "liquid_preview_whitewater",
}


def test_workflow_stage_look_binds_each_control_to_its_owner(monkeypatch):
    """Display choices are scene-scoped; surface/whitewater gates are the domain's."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, scene_settings, domain_settings = _stage_context(
        surface_enabled=True,
        whitewater_enabled=True,
        scene_overrides={"liquid_preview_enabled": True,
                         "liquid_view_mode": "SURFACE_PARTICLES"},
    )

    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    drawn = {call["name"]: call["data"] for call in look.prop_calls}
    assert set(drawn) == set(ui_stages.LOOK_PROPS)
    for name, data in drawn.items():
        owner = scene_settings if name in _LOOK_SCENE_OWNED else domain_settings
        assert data is owner, name

    materials = ui_stages.FLUIDSIM_STAGE_PT_look_materials
    assert materials.bl_parent_id == ui_stages.FLUIDSIM_STAGE_PT_look.bl_idname
    assert "DEFAULT_CLOSED" in materials.bl_options
    layout = _draw_stage(materials, context)
    drawn = {call["name"]: call["data"] for call in layout.prop_calls}
    assert set(drawn) == set(ui_stages.LOOK_MATERIAL_PROPS)
    assert all(data is scene_settings for data in drawn.values())


def test_workflow_stage_look_hides_inactive_controls(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")

    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "SURFACE"}
    )
    assert set(_draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context).props) == {
        "show_surface",
        "show_particles",
        "view_surface",
        "view_particles",
        "surface_enabled",
        "whitewater_enabled",
        "show_overlay",
        "liquid_display_mode",
    }, "particle, smoothing, whitewater-amount and preview controls need their gate on"

    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "PARTICLES"},
        surface_enabled=True,
    )
    drawn = set(_draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context).props)
    assert {"particle_display_fraction", "particle_display_scale"} <= drawn
    assert "surface_smooth_iterations" in drawn

    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "SURFACE"}, whitewater_enabled=True
    )
    drawn = set(_draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context).props)
    assert {"ww_emission_rate", "show_whitewater"} <= drawn
    assert not {"particle_display_fraction", "particle_display_scale"} & drawn

    materials = ui_stages.FLUIDSIM_STAGE_PT_look_materials
    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "SURFACE"}
    )
    assert set(_draw_stage(materials, context).props) == {"surface_material"}
    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "PARTICLES"}, whitewater_enabled=True
    )
    assert set(_draw_stage(materials, context).props) == {
        "particle_material",
        "whitewater_material",
    }


def test_workflow_stage_look_has_one_whitewater_row(monkeypatch):
    """Simulate and show share one row (checkbox plus eye); no second Whitewater box."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, scene_settings, _domain = _stage_context(
        whitewater_enabled=True,
        scene_overrides={"liquid_view_mode": "SURFACE", "liquid_display_mode": "PREVIEW",
                         "liquid_preview_enabled": True, "show_whitewater": True},
    )
    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    names = [call["name"] for call in look.prop_calls]
    assert names.count("whitewater_enabled") == 1
    assert names.count("show_whitewater") == 1
    assert "liquid_preview_whitewater" not in names
    eye = next(call for call in look.prop_calls if call["name"] == "show_whitewater")
    assert eye["text"] == "" and eye["icon"] == "HIDE_OFF"
    assert [c for c in look.prop_calls if c["name"] == "whitewater_enabled"][0].get("text") is None


def test_look_materials_follow_the_eyes_as_well_as_the_render_flags(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, _scene, _domain = _stage_context(
        scene_overrides={"liquid_view_mode": "HIDDEN", "view_particles": True}
    )
    drawn = set(_draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look_materials, context).props)
    assert "particle_material" in drawn      # shown in the 3D view, though not rendered
    assert "surface_material" not in drawn


def _patch_bake_runtime(
    monkeypatch, ui_stages, *, status=None, action="START", cache_dir=None, managed=False
):
    """Stub the runtime probe and cache lookup the shared bake draws consult."""
    ui_scene = sys.modules[ui_stages.draw_cache_bake.__module__]
    ui_cache_state = importlib.import_module(
        "fluidSim_warp_blender51.blender.ui_cache_state"
    )
    cache_manager = importlib.import_module("fluidSim_warp_blender51.blender.cache_manager")
    monkeypatch.setattr(
        ui_scene,
        "activity_ui_state",
        lambda _scene: {"id": status or "IDLE", "owns_scene": False},
    )
    monkeypatch.setattr(
        ui_scene, "_runtime_ui_state", lambda: (None, "cuda:0", True, "")
    )
    monkeypatch.setattr(ui_scene, "_cache_directory", lambda _scene: cache_dir)
    monkeypatch.setattr(
        cache_manager, "is_managed_cache_directory", lambda _path: managed
    )
    monkeypatch.setattr(
        ui_cache_state,
        "production_bake_action",
        lambda _directory, _end=None: SimpleNamespace(
            action=action, message="Existing cache", destructive=action == "RESTART",
            warning=False,
        ),
    )


def test_workflow_stage_bake_binds_controls_and_reuses_the_shared_bake_draw(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    _patch_bake_runtime(monkeypatch, ui_stages)
    context, scene_settings, domain_settings = _stage_context()

    layout = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_bake, context)
    drawn = {call["name"]: call["data"] for call in layout.prop_calls}
    assert drawn["cache_path"] is scene_settings
    assert drawn["export_attributes"] is domain_settings
    for name in ui_stages.BAKE_DELEGATED_PROPS:
        assert drawn[name] is scene_settings, name
    operators = {op["id"] for op in layout.operators}
    assert {
        "fluidsim.cache_preview_start",
        "fluidsim.bake_start",
        "fluidsim.export_frame",
    } <= operators


def test_workflow_stage_bake_follows_the_shared_bake_state_machine(monkeypatch):
    """Resume / restart / cancel come from the shared draw, never a stage copy."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    bake = ui_stages.FLUIDSIM_STAGE_PT_bake

    _patch_bake_runtime(monkeypatch, ui_stages, action="RESUME")
    context, _scene, _domain = _stage_context()
    operators = [op["id"] for op in _draw_stage(bake, context).operators]
    assert "fluidsim.bake_resume" in operators
    assert "fluidsim.bake_start" not in operators

    _patch_bake_runtime(monkeypatch, ui_stages, action="RESTART")
    context, _scene, _domain = _stage_context()
    layout = _draw_stage(bake, context)
    start = [op for op in layout.operators if op["id"] == "fluidsim.bake_start"]
    assert start and "Restart" in start[0]["text"]

    _patch_bake_runtime(monkeypatch, ui_stages)
    context, _scene, _domain = _stage_context(
        scene_overrides={"bake_status": "RUNNING"}
    )
    operators = [op["id"] for op in _draw_stage(bake, context).operators]
    assert "fluidsim.bake_cancel" in operators
    assert "fluidsim.bake_start" not in operators


def test_workflow_stage_bake_headless_command_is_advanced_only(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    _patch_bake_runtime(monkeypatch, ui_stages)
    bake = ui_stages.FLUIDSIM_STAGE_PT_bake

    context, _scene, _domain = _stage_context(ui_mode="ADVANCED")
    assert "fluidsim.copy_bake_command" in {
        op["id"] for op in _draw_stage(bake, context).operators
    }
    context, _scene, _domain = _stage_context(ui_mode="BASIC")
    assert "fluidsim.copy_bake_command" not in {
        op["id"] for op in _draw_stage(bake, context).operators
    }


def test_workflow_stage_bake_storage_shelf_edits_scene_cache_settings(monkeypatch):
    """Storage & Range keeps every cache setting reachable now the Scene tab dropped them."""
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    shelf = ui_stages.FLUIDSIM_STAGE_PT_bake_storage
    assert shelf.bl_parent_id == ui_stages.FLUIDSIM_STAGE_PT_bake.bl_idname
    assert "DEFAULT_CLOSED" in shelf.bl_options

    # Cache settings are scene-level: reachable in Basic mode and before a domain exists.
    for overrides in ({}, {"ui_mode": "BASIC"}, {"with_domain": False}):
        context, _scene, _domain = _stage_context(**overrides)
        assert shelf.poll(context), overrides

    opened, scene_settings, _domain = _stage_context(
        scene_overrides={"cache_use_custom_range": True}
    )
    drawn = {call["name"]: call["data"] for call in _draw_stage(shelf, opened).prop_calls}
    assert set(drawn) == set(ui_stages.BAKE_STORAGE_PROPS)
    assert all(data is scene_settings for data in drawn.values())

    closed, _scene, _domain = _stage_context()
    drawn = set(_draw_stage(shelf, closed).props)
    assert "cache_use_custom_range" in drawn
    assert not {"cache_frame_start", "cache_frame_end"} & drawn


def test_workflow_stage_bake_manage_shelf_needs_a_recognized_cache(monkeypatch):
    _install_bpy_stub(monkeypatch)
    from pathlib import Path

    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    manage = ui_stages.FLUIDSIM_STAGE_PT_bake_manage
    assert manage.bl_parent_id == ui_stages.FLUIDSIM_STAGE_PT_bake.bl_idname
    assert "DEFAULT_CLOSED" in manage.bl_options
    context, _scene, _domain = _stage_context()

    _patch_bake_runtime(monkeypatch, ui_stages, cache_dir=None)
    assert not manage.poll(context)
    _patch_bake_runtime(monkeypatch, ui_stages, cache_dir=Path("cache"), managed=False)
    assert not manage.poll(context)

    _patch_bake_runtime(monkeypatch, ui_stages, cache_dir=Path("cache"), managed=True)
    assert manage.poll(context)
    # An existing cache stays manageable even when the scene lost its domain.
    empty, _scene, _domain = _stage_context(with_domain=False)
    assert manage.poll(empty)

    operators = {op["id"] for op in _draw_stage(manage, context).operators}
    assert operators == {
        "fluidsim.cache_integrity_scan",
        "fluidsim.cache_remove_orphans",
        "fluidsim.cache_move",
        "fluidsim.cache_rename",
        "fluidsim.cache_open_folder",
        "fluidsim.cache_free",
    }


def test_scene_tab_leaves_transport_and_cache_to_the_sidebar(monkeypatch):
    """The old per-topic cache panels stay gone; one Cache & Bake panel remains.

    The Bake stage keeps every cache control, and Properties lists them too in
    ``FLUIDSIM_PT_scene_cache_bake`` so All Simulation Settings reaches them all.
    """
    _install_bpy_stub(monkeypatch)
    from pathlib import Path

    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")

    removed = (
        "FLUIDSIM_PT_scene_transport",
        "FLUIDSIM_PT_scene_cache",
        "FLUIDSIM_PT_cache_playback",
        "FLUIDSIM_PT_cache_range",
        "FLUIDSIM_PT_cache_storage",
        "FLUIDSIM_PT_cache_bake",
        "FLUIDSIM_PT_cache_manage",
    )
    scene_ids = {cls.bl_idname for cls in ui_scene.SCENE_PANEL_CLASSES}
    assert not scene_ids & set(removed)
    assert not [name for name in removed if hasattr(ui_scene, name)]
    assert "FLUIDSIM_PT_scene_control" in scene_ids, "Status & Runtime stays in Scene"
    assert "FLUIDSIM_PT_scene_cache_bake" in scene_ids, "Cache & Bake is listed in Properties"

    # Every control those panels drew is reachable from the Bake stage and shelves.
    _patch_bake_runtime(
        monkeypatch,
        ui_stages,
        cache_dir=Path("cache"),
        managed=True,
    )
    context, _scene, _domain = _stage_context(
        scene_overrides={"cache_use_custom_range": True}
    )
    reachable_props = set()
    reachable_ops = set()
    for panel in (
        ui_stages.FLUIDSIM_STAGE_PT_bake,
        ui_stages.FLUIDSIM_STAGE_PT_bake_storage,
        ui_stages.FLUIDSIM_STAGE_PT_bake_manage,
    ):
        layout = _draw_stage(panel, context)
        reachable_props |= set(layout.props)
        reachable_ops |= {op["id"] for op in layout.operators}
    assert {
        "cache_path",
        "bake_start",
        "bake_end",
        "bake_progress",
        "cache_compress",
        "checkpoint_interval",
        "cache_use_custom_range",
        "cache_frame_start",
        "cache_frame_end",
    } <= reachable_props
    assert {
        "fluidsim.cache_preview_start",
        "fluidsim.bake_start",
        "fluidsim.copy_bake_command",
        "fluidsim.cache_integrity_scan",
        "fluidsim.cache_free",
    } <= reachable_ops


def test_workflow_stages_look_and_bake_without_a_domain_stay_quiet(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    _patch_bake_runtime(monkeypatch, ui_stages)
    context, scene_settings, _domain = _stage_context(with_domain=False)

    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    assert not look.props and not look.operators
    assert any("domain" in label["text"].lower() for label in look.labels)

    # Only the scene-level cache location stays editable; nothing can be baked yet.
    bake = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_bake, context)
    assert [call["name"] for call in bake.prop_calls] == ["cache_path"]
    assert bake.prop_calls[0]["data"] is scene_settings
    assert not bake.operators
    assert any("domain" in label["text"].lower() for label in bake.labels)
    assert not ui_stages.FLUIDSIM_STAGE_PT_look_materials.poll(context)


def test_physics_context_uses_existing_scene_and_object_owners(monkeypatch):
    _install_bpy_stub(monkeypatch)
    from pathlib import Path

    root = Path(__file__).resolve().parents[2] / "fluidSim_warp_blender51"
    module_path = root / "blender" / "ui_physics.py"
    assert module_path.is_file(), "1.0.255 contextual Physics adapter is missing"

    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")
    output_publication = _reload_module(
        "fluidSim_warp_blender51.blender.output_publication"
    )
    scene_settings = SimpleNamespace(domain_object=None)
    scene = SimpleNamespace(fluidsim=scene_settings)

    input_obj = SimpleNamespace(
        fluidsim=SimpleNamespace(role="SOURCE"),
        get=lambda _key, default=None: default,
    )
    context = SimpleNamespace(scene=scene, object=input_obj)
    assert ui_physics.physics_object_kind(context) == "INPUT"

    scene_settings.domain_object = input_obj
    assert ui_physics.physics_object_kind(context) == "DOMAIN"

    output_obj = SimpleNamespace(
        fluidsim=SimpleNamespace(role="NONE"),
        get=lambda key, default=None: (
            output_publication.SURFACE_NAME
            if key == output_publication.OUTPUT_TAG
            else default
        ),
    )
    scene_settings.domain_object = None
    context.object = output_obj
    assert ui_physics.physics_object_kind(context) == "SURFACE"

    assert len({cls.bl_idname for cls in ui_physics.PHYSICS_PANEL_CLASSES}) == len(
        ui_physics.PHYSICS_PANEL_CLASSES
    )
    assert all(cls.bl_context == "physics" for cls in ui_physics.PHYSICS_PANEL_CLASSES)


def test_physics_domain_panel_edits_the_object_datablock(monkeypatch):
    """The Physics domain tab is the real home: it edits ``obj.fluidsim_domain``.

    Post Phase-3 migration the solver reads ``active_domain_settings`` (i.e.
    ``obj.fluidsim_domain``); a domain control still bound to ``scene.fluidsim``
    would write a datablock the solver ignores. The poll-gated domain mirror
    must therefore bind its props to the object datablock, while a non-domain
    active object leaves the mirror unpolled.
    """
    _install_bpy_stub(monkeypatch)
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")

    domain_settings = SimpleNamespace(
        domain_object=None,
        voxel_size=0.037,
        resolution_divisions=64,
        particles_per_voxel=12,
        max_particles=1_234_567,
        auto_grow_particles=True,
        topology_expand=1,
        open_boundaries=False,
    )
    scene_settings = SimpleNamespace(
        domain_object=None,
        schema_version=1,
        ui_mode="ADVANCED",
        voxel_size=0.999,
        particles_per_voxel=1,
        max_particles=1,
        auto_grow_particles=False,
        topology_expand=0,
        open_boundaries=True,
    )
    domain_obj = SimpleNamespace(
        fluidsim=split_settings(SimpleNamespace(role="NONE")),
        fluidsim_domain=domain_settings,
        get=lambda _key, default=None: default,
    )
    scene_settings.domain_object = domain_obj
    scene = SimpleNamespace(fluidsim=split_settings(scene_settings))
    context = SimpleNamespace(scene=scene, object=domain_obj)

    assert ui_physics.physics_object_kind(context) == "DOMAIN"

    domain_panel = next(
        cls for cls in ui_physics.DOMAIN_PANEL_CLASSES
        if cls.bl_idname.endswith("scene_domain")
    )
    assert domain_panel.poll(context) is True

    panel = domain_panel()
    panel.layout = _Layout()
    panel.draw(context)

    voxel = [call for call in panel.layout.prop_calls if call["name"] == "resolution_divisions"]
    assert voxel, "domain panel did not draw resolution_divisions"
    assert voxel[0]["data"] is domain_settings, (
        "Physics domain panel must edit obj.fluidsim_domain (the owner the solver "
        "reads), not the stale scene.fluidsim copy"
    )

    # A non-domain active object → the domain mirror must not poll.
    other_obj = SimpleNamespace(
        fluidsim=split_settings(SimpleNamespace(role="NONE")),
        get=lambda _key, default=None: default,
    )
    scene_settings.domain_object = other_obj
    assert ui_physics.physics_object_kind(context) == "NONE"
    assert domain_panel.poll(context) is False


@pytest.mark.parametrize("kind", ["FOAM", "BUBBLES", "SPRAY"])
def test_separate_whitewater_outputs_keep_the_common_whitewater_panels(monkeypatch, kind):
    """B73: SEPARATE-mode stream outputs keep emission/classification/lifetime."""
    _install_bpy_stub(monkeypatch)
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")
    ui_scene = ui_physics.ui_scene
    always = classmethod(lambda cls, _context: True)
    monkeypatch.setattr(ui_physics.FluidSimPhysicsPanel, "poll", always)
    monkeypatch.setattr(ui_scene.FluidSimScenePanel, "poll", always)
    for name in ("_domain_visible", "_whitewater_enabled", "_advanced_visible"):
        monkeypatch.setattr(ui_scene, name, lambda _context: True)
    current = {"kind": kind}
    monkeypatch.setattr(ui_physics, "physics_object_kind", lambda _c: current["kind"])
    by_suffix = {
        cls.bl_idname.removeprefix("FLUIDSIM_PT_physics_whitewater_"): cls
        for cls in ui_physics.WHITEWATER_PANEL_CLASSES
    }

    for suffix in ("scene_whitewater", "whitewater_emission",
                   "whitewater_classification", "whitewater_life"):
        assert by_suffix[suffix].poll(SimpleNamespace()), suffix
    # The stream's own output panel draws its dynamics; no duplicate grid.
    assert not by_suffix["whitewater_dynamics"].poll(SimpleNamespace())
    current["kind"] = "WHITEWATER"
    assert all(cls.poll(SimpleNamespace()) for cls in by_suffix.values())
    current["kind"] = "SURFACE"
    assert not any(cls.poll(SimpleNamespace()) for cls in by_suffix.values())


SCENE_TAB_PANEL_IDS = frozenset({
    "FLUIDSIM_PT_scene_lifecycle",
    "FLUIDSIM_PT_scene_control",
    "FLUIDSIM_PT_scene_pending",
    "FLUIDSIM_PT_scene_live_timeline",
    "FLUIDSIM_PT_scene_setup",
    "FLUIDSIM_PT_scene_presets",
    "FLUIDSIM_PT_scene_outputs",
    "FLUIDSIM_PT_output_display",
    "FLUIDSIM_PT_output_materials",
    "FLUIDSIM_PT_scene_cache_bake",
    "FLUIDSIM_PT_scene_diagnostics",
    "FLUIDSIM_PT_scene_runtime_stats",
    "FLUIDSIM_PT_diagnostics_benchmark",
    "FLUIDSIM_PT_diagnostics_report",
})


def test_scene_tab_registers_every_domain_panel(monkeypatch):
    """"All Simulation Settings" opens the Scene tab, so it carries every setting.

    The Scene tab registers the scene-owned panels plus every domain panel
    (Surface > Resolution & Cadence, Simulation, Whitewater, ...); the same draw
    sources are also mirrored onto the domain's Physics tab. Scene-owned
    panels register first because two domain panels are their children.
    """
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")

    scene_owned = {cls.bl_idname for cls in ui_scene.SCENE_PANEL_CLASSES}
    draw_sources = {cls.bl_idname for cls in ui_scene.DOMAIN_DRAW_SOURCE_CLASSES}
    assert scene_owned == SCENE_TAB_PANEL_IDS
    assert len(scene_owned) == len(ui_scene.SCENE_PANEL_CLASSES)
    assert len(draw_sources) == len(ui_scene.DOMAIN_DRAW_SOURCE_CLASSES) == 29
    assert not scene_owned & draw_sources
    assert ui_scene.SCENE_TAB_PANEL_CLASSES == (
        ui_scene.SCENE_PANEL_CLASSES + ui_scene.DOMAIN_DRAW_SOURCE_CLASSES)
    assert "FLUIDSIM_PT_surface_resolution" in draw_sources
    assert all(cls.bl_context == "scene" for cls in ui_scene.SCENE_TAB_PANEL_CLASSES)
    # Parents register before children.
    seen = set()
    for cls in ui_scene.SCENE_TAB_PANEL_CLASSES:
        parent = getattr(cls, "bl_parent_id", "")
        assert not parent or parent in seen, (cls.bl_idname, parent)
        seen.add(cls.bl_idname)

    registered = []
    monkeypatch.setattr(ui_scene.bpy.utils, "register_class", registered.append,
                        raising=False)
    ui_scene.register()
    assert tuple(registered) == ui_scene.SCENE_TAB_PANEL_CLASSES

    mirrored = {
        cls.bl_idname
        for cls in (
            *ui_physics.DOMAIN_SOURCE_PANELS,
            *ui_physics.SURFACE_SOURCE_PANELS,
            *ui_physics.WHITEWATER_SOURCE_PANELS,
        )
    }
    assert mirrored == draw_sources, (
        "every unregistered domain draw source must be mirrored into Physics "
        "Properties, and nothing else may be")


def test_formerly_scene_only_domain_panels_are_physics_domain_mirrors(monkeypatch):
    """Height Fill, Persistent Attributes and Profiling had no other UI.

    The staged sidebar does not draw them, so removing them from the Scene tab
    without a Physics home would strand ``height_*``, the ``attrs_*`` inventory
    and ``profiling_*``. The two that were children of kept Scene panels become
    top-level mirror panels with an explicit ``bl_order``.
    """
    _install_bpy_stub(monkeypatch)
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")

    by_source = {
        cls.__name__: cls for cls in ui_physics.DOMAIN_PANEL_CLASSES
    }
    root = "FLUIDSIM_PT_physics_root"
    height = by_source["FLUIDSIM_PT_physics_domain_scene_height"]
    attributes = by_source["FLUIDSIM_PT_physics_domain_output_attributes"]
    profiling = by_source["FLUIDSIM_PT_physics_domain_diagnostics_profiling"]
    assert (height.bl_parent_id, height.bl_order) == (root, 30)
    assert (attributes.bl_parent_id, attributes.bl_order) == (root, 80)
    assert (profiling.bl_parent_id, profiling.bl_order) == (root, 100)
    for child in ("surface", "particles", "whitewater"):
        panel = by_source[f"FLUIDSIM_PT_physics_domain_attrs_{child}"]
        assert panel.bl_parent_id == attributes.bl_idname
    assert all(
        cls.bl_context == "physics" for cls in by_source.values()
    )


def test_attribute_group_draws_nothing_without_a_designated_domain(monkeypatch):
    """An output object outlives the domain assignment, so its Physics panel
    reaches ``_draw_attribute_group`` with no domain settings group. That is the
    one place a missing group is expected; it must draw nothing, not raise."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    layout = _Layout()
    ui_scene._draw_attribute_group(layout, None, "surface")
    assert layout.props == []

    # With a group the toggles are bound to it.
    domain = _PermissiveSettings({"export_attributes": True})
    layout = _Layout()
    ui_scene._draw_attribute_group(layout, domain, "particles")
    assert layout.prop_calls
    assert all(call["data"] is domain for call in layout.prop_calls)


def test_object_role_panel_leads_with_native_type_dropdown_then_batch_helpers(monkeypatch):
    """Role is a native Type dropdown; the tag operators become batch helpers (D6).

    The primary control is ``obj.fluidsim.role`` drawn as a dropdown (drawn
    first), and the per-selection tag operators are retained below as
    "Apply to Selected" batch helpers.
    """
    _install_bpy_stub(monkeypatch)
    ui_object = _reload_module("fluidSim_warp_blender51.blender.ui_object")

    settings = SimpleNamespace(role="NONE", enabled=False)
    obj = SimpleNamespace(fluidsim=settings)
    scene = SimpleNamespace(fluidsim=SimpleNamespace())
    context = SimpleNamespace(scene=scene, object=obj, selected_objects=(obj,))

    assert ui_object.FLUIDSIM_PT_object_role.poll(context) is True

    panel = ui_object.FLUIDSIM_PT_object_role()
    panel.layout = _Layout()
    panel.draw(context)

    # Dropdown is the primary control: the first property drawn is ``role``,
    # bound to the object's own settings.
    assert panel.layout.props[0] == "role", (
        "the native Type dropdown (role) must be the first control drawn"
    )
    role_calls = [c for c in panel.layout.prop_calls if c["name"] == "role"]
    assert role_calls and role_calls[0]["data"] is settings

    # The batch tag helpers are retained below.
    op_ids = {op["id"] for op in panel.layout.operators}
    assert {
        "fluidsim.tag_liquid_emitter",
        "fluidsim.tag_liquid_sink",
        "fluidsim.tag_collider",
        "fluidsim.tag_force_region",
        "fluidsim.tag_field_source",
    } <= op_ids, "the Apply-to-Selected batch tag operators must remain available"


@pytest.mark.parametrize("role, overrides, shown", [
    ("SOURCE", {"source_region_kind": "POINTS"}, True),
    ("SOURCE", {"source_region_kind": "VOLUME_GRID"}, True),
    ("SINK", {"sink_region_kind": "VOLUME_GRID"}, True),
    ("FIELD", {"field_region_kind": "ANALYTIC"}, True),
    ("FIELD", {"field_region_kind": "VOLUME_GRID"}, True),
    ("SOURCE", {"source_region_kind": "MESH_SOLID"}, True),
    ("SINK", {"sink_region_kind": "MESH_SHELL"}, True),
    ("SOURCE", {"source_region_kind": "ANALYTIC"}, False),
    ("SINK", {"sink_region_kind": "ANALYTIC"}, False),
    ("FORCE", {}, False),
])
def test_region_panel_shows_evaluation_for_every_evaluated_input(
        monkeypatch, role, overrides, shown):
    """B47: point, volume and field inputs follow ``mesh_evaluation_mode`` too.

    The setting was drawn only for mesh regions, so a point/volume/field
    source's First Sim Frame / Every Sim Frame choice was invisible.
    Analytic liquid sources/sinks and force regions are re-read every frame
    and have no evaluation choice.
    """
    _install_bpy_stub(monkeypatch)
    ui_object = _reload_module("fluidSim_warp_blender51.blender.ui_object")
    settings = _PermissiveSettings(dict(
        role=role, enabled=True, source_ui_schema_version=5,
        source_mode="PARTICLES",
        point_source_representation="RASTERIZED_REGION", **overrides))
    obj = SimpleNamespace(fluidsim=settings)
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace()), object=obj,
        selected_objects=(obj,))

    panel = ui_object.FLUIDSIM_PT_object_region()
    panel.layout = _Layout()
    panel.draw(context)

    drawn = [call for call in panel.layout.prop_calls
             if call["name"] == "mesh_evaluation_mode"]
    assert bool(drawn) is shown
    assert all(call["data"] is settings for call in drawn)
    assert len(drawn) <= 1


def test_add_menu_exposes_a_fluid_domain_entry(monkeypatch):
    """The ``VIEW3D_MT_add`` draw contributes a first-class Fluid Domain entry.

    Spec O4/§7 makes a domain an Add-menu citizen. The contributed operator
    carries a stable idname and a non-empty tooltip, and the drawn menu entry
    reads "Fluid Domain (FluidSim)".
    """
    _install_bpy_stub(monkeypatch)
    menus = _reload_module("fluidSim_warp_blender51.blender.menus")

    op_cls = menus.FLUIDSIM_OT_add_domain
    assert op_cls.bl_idname == "fluidsim.add_domain"
    assert str(getattr(op_cls, "bl_description", "")).strip(), (
        "the Add-menu operator must carry a non-empty tooltip"
    )

    menu_self = SimpleNamespace(layout=_Layout())
    menus.draw_add_menu(menu_self, SimpleNamespace())
    add_ops = [op for op in menu_self.layout.operators if op["id"] == "fluidsim.add_domain"]
    assert add_ops, "VIEW3D_MT_add draw must contribute the fluidsim.add_domain entry"
    assert add_ops[0].get("text") == "Fluid Domain (FluidSim)"


def test_add_domain_operator_creates_and_designates_a_new_active_domain(monkeypatch):
    """Executing the operator creates a domain object and makes it the active one.

    Multiple domain objects may coexist; the designated ``fluidsim.domain_object``
    is the active one. Adding a domain therefore creates a fresh object and
    selects/activates it.
    """
    _install_bpy_stub(monkeypatch)
    menus = _reload_module("fluidSim_warp_blender51.blender.menus")

    created = SimpleNamespace(name="FluidSim Domain", selected=False)
    created.select_set = lambda value: setattr(created, "selected", value)
    monkeypatch.setattr(menus, "create_domain_object", lambda scene, cursor=None: created)

    scene = SimpleNamespace(fluidsim=SimpleNamespace(domain_object=None))
    active_holder = SimpleNamespace(active=None)
    context = SimpleNamespace(
        scene=scene,
        view_layer=SimpleNamespace(objects=active_holder),
    )

    result = menus.FLUIDSIM_OT_add_domain().execute(context)
    assert result == {"FINISHED"}
    assert created.selected is True
    assert active_holder.active is created, "the new domain becomes the active object"


def test_add_domain_stands_the_default_box_on_the_3d_cursor(monkeypatch):
    """Add > Fluid Domain centres the default box on the cursor, base at its Z."""
    fake_bpy = _install_bpy_stub(monkeypatch)
    menus = _reload_module("fluidSim_warp_blender51.blender.menus")
    from fluidSim_warp_blender51.blender.solver_settings import (
        DEFAULT_DOMAIN_MAX, DEFAULT_DOMAIN_MIN)

    class _Mesh:
        def from_pydata(self, verts, _edges, _faces):
            self.verts = verts

        def update(self):
            pass

    fake_bpy.data = SimpleNamespace(
        meshes=SimpleNamespace(new=lambda _name: _Mesh()),
        objects=SimpleNamespace(
            new=lambda name, data: SimpleNamespace(name=name, data=data, location=(0.0, 0.0, 0.0))),
    )
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(domain_object=None),
        collection=SimpleNamespace(objects=SimpleNamespace(link=lambda _obj: None)),
        cursor=SimpleNamespace(location=(3.0, -1.5, 0.75)),
    )
    context = SimpleNamespace(scene=scene, view_layer=SimpleNamespace(objects=None))
    assert menus.FLUIDSIM_OT_add_domain().execute(context) == {"FINISHED"}

    obj = scene.fluidsim.domain_object
    world = [tuple(v + o for v, o in zip(vert, obj.location)) for vert in obj.data.verts]
    lo = tuple(min(c[i] for c in world) for i in range(3))
    hi = tuple(max(c[i] for c in world) for i in range(3))
    assert ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]) == (3.0, -1.5, 0.75)
    assert tuple(h - l for h, l in zip(hi, lo)) == tuple(
        h - l for h, l in zip(DEFAULT_DOMAIN_MAX, DEFAULT_DOMAIN_MIN)), "size stays the default"
    # Scripted creation without a cursor still spans the canonical fallback box.
    assert menus.create_domain_object(scene).location == (0.0, 0.0, 0.0)


def test_add_domain_is_greyed_while_a_production_bake_runs(monkeypatch):
    _install_bpy_stub(monkeypatch)
    menus = _reload_module("fluidSim_warp_blender51.blender.menus")
    from fluidSim_warp_blender51.blender import production_bake

    messages = []
    monkeypatch.setattr(menus.FLUIDSIM_OT_add_domain, "poll_message_set",
                        classmethod(lambda _cls, text: messages.append(text)), raising=False)
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim=SimpleNamespace()))
    monkeypatch.setattr(production_bake, "bake_is_active", lambda _scene: False)
    monkeypatch.setattr(production_bake, "any_bake_active", lambda: False)
    assert menus.FLUIDSIM_OT_add_domain.poll(context) is True
    monkeypatch.setattr(production_bake, "any_bake_active", lambda: True)
    assert menus.FLUIDSIM_OT_add_domain.poll(context) is False
    assert messages == ["A Production Bake is running in another scene"]


def test_every_domain_designation_presents_a_wire_unrendered_boundary(monkeypatch):
    """B72: Add > Fluid Domain and Use Active as Domain match Guided Setup."""
    fake_bpy = _install_bpy_stub(monkeypatch)
    menus = _reload_module("fluidSim_warp_blender51.blender.menus")

    class _Mesh:
        def from_pydata(self, *_args):
            pass

        def update(self):
            pass

    linked = []
    fake_bpy.data = SimpleNamespace(
        meshes=SimpleNamespace(new=lambda _name: _Mesh()),
        objects=SimpleNamespace(
            new=lambda name, data: SimpleNamespace(
                name=name, data=data, display_type="TEXTURED",
                hide_render=False, show_in_front=False,
            )
        ),
    )
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(domain_object=None),
        collection=SimpleNamespace(objects=SimpleNamespace(link=linked.append)),
    )
    added = menus.create_domain_object(scene)
    assert scene.fluidsim.domain_object is added and linked == [added]
    assert (added.display_type, added.hide_render, added.show_in_front) == (
        "WIRE", True, True)

    operators = _reload_module("fluidSim_warp_blender51.operators")
    artist_box = SimpleNamespace(
        name="Tank", type="MESH", fluidsim=SimpleNamespace(role="NONE"),
        display_type="SOLID", hide_render=False, show_in_front=False,
    )
    context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(domain_object=None, status="")),
        active_object=artist_box,
        object=artist_box,
    )
    assert operators.FLUIDSIM_OT_use_active_as_domain().execute(context) == {"FINISHED"}
    assert (artist_box.display_type, artist_box.hide_render, artist_box.show_in_front) == (
        "WIRE", True, True)


def test_scene_domain_panel_keys_off_the_active_domain_object(monkeypatch):
    """Scene-Properties domain settings follow the designated domain object.

    A scene may designate any of several domain objects via
    ``fluidsim.domain_object``; the Scene-Properties domain panel must edit
    that object's ``fluidsim_domain`` (the datablock the solver reads), while
    the ``domain_object`` identity selector itself stays bound to
    ``scene.fluidsim``. Re-designating a second domain re-targets the panel --
    that is what "multiple domains" means for this single-scene UI.
    """
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    def _domain_settings(voxel):
        return SimpleNamespace(
            domain_object=None,
            voxel_size=voxel,
            resolution_divisions=64,
            particles_per_voxel=8,
            max_particles=1000,
            auto_grow_particles=False,
            topology_expand=0,
            open_boundaries=False,
        )

    settings_a = _domain_settings(0.010)
    settings_b = _domain_settings(0.020)
    domain_a = SimpleNamespace(fluidsim_domain=settings_a)
    domain_b = SimpleNamespace(fluidsim_domain=settings_b)
    scene_settings = SimpleNamespace(schema_version=1, domain_object=domain_a)
    scene = SimpleNamespace(fluidsim=scene_settings)
    context = SimpleNamespace(scene=scene)

    panel = ui_scene.FLUIDSIM_PT_scene_domain()
    panel.layout = _Layout()
    panel.draw(context)

    voxel = [c for c in panel.layout.prop_calls if c["name"] == "resolution_divisions"]
    assert voxel and voxel[0]["data"] is settings_a, (
        "domain settings must edit the designated domain object's fluidsim_domain"
    )
    identity = [c for c in panel.layout.prop_calls if c["name"] == "domain_object"]
    assert identity and identity[0]["data"] is scene_settings, (
        "the domain_object identity selector stays on scene.fluidsim"
    )

    # Re-designate the second domain object -> the panel re-targets its settings.
    scene_settings.domain_object = domain_b
    panel.layout = _Layout()
    panel.draw(context)
    voxel = [c for c in panel.layout.prop_calls if c["name"] == "resolution_divisions"]
    assert voxel and voxel[0]["data"] is settings_b, (
        "switching the designated domain must re-target the Scene domain settings"
    )


def test_capacity_suggestion_poll_and_dialog_are_scene_owned(monkeypatch):
    _install_bpy_stub(monkeypatch)
    bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="safe",
        label="Safe",
        changes={"max_particles": 12},
        estimated_bytes=1,
        budget_bytes=2,
    )
    plan = SimpleNamespace(
        scene_signature="identical-content", suggestions=(suggestion,), blockers=()
    )
    first = SimpleNamespace(fluidsim=SimpleNamespace(max_particles=8))
    second = SimpleNamespace(fluidsim=SimpleNamespace(max_particles=8))
    bridge.session().set_capacity_plan(first, plan)
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)

    assert (
        operators.FLUIDSIM_OT_apply_capacity_suggestion.poll(
            SimpleNamespace(scene=first)
        )
        is True
    )
    assert (
        operators.FLUIDSIM_OT_apply_capacity_suggestion.poll(
            SimpleNamespace(scene=second)
        )
        is False
    )

    dialogs = []
    context_first = SimpleNamespace(
        scene=first,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda op, width: (
                dialogs.append((op, width)) or {"RUNNING_MODAL"}
            )
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "safe"
    assert op.invoke(context_first, None) == {"RUNNING_MODAL"}

    refreshed = []
    monkeypatch.setattr(
        bridge, "refresh_capacity_plan", lambda scene: refreshed.append(scene) or plan
    )
    assert op.execute(SimpleNamespace(scene=second)) == {"CANCELLED"}
    assert refreshed == []
    assert second.fluidsim.max_particles == 8


def test_capacity_dialog_rechecks_grown_pool_reinitialize_with_authored_model(
    monkeypatch,
):
    _install_bpy_stub(monkeypatch)
    bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    operators = _reload_module("fluidSim_warp_blender51.operators")
    domain_settings = SimpleNamespace(max_particles=1024)
    domain = SimpleNamespace(
        fluidsim_domain=domain_settings,
        location=(0.0, 0.0, 0.0),
        dimensions=(4.0, 4.0, 4.0),
    )
    fs = SimpleNamespace(
        domain_object=domain,
        max_particles=111,
        status="",
    )
    scene = SimpleNamespace(fluidsim=fs)
    sess = bridge.session()
    sess.solver = SimpleNamespace(
        settings=SimpleNamespace(device="cuda:0", max_particles=65_536),
        particles=SimpleNamespace(capacity=65_536),
        device="cuda:0",
    )
    sess.scene_identity = bridge.scene_identity(scene)
    from fluidSim_warp_blender51.blender import simulation_admission

    monkeypatch.setattr(
        simulation_admission,
        "build_settings",
        lambda _scene: SimpleNamespace(
            device="cuda:0", max_particles=int(domain_settings.max_particles)
        ),
    )
    from fluidSim_warp_blender51.sim import memory_safety

    monkeypatch.setattr(
        memory_safety,
        "vram_snapshot",
        lambda _device: {
            "gpu_total_bytes": 16 * 1024**3,
            "gpu_free_bytes": 12 * 1024**3,
        },
    )
    planned = []

    def plan_scene(_scene, settings, _resources, *, depsgraph=None, additional_transaction_bytes=0):
        capacity = int(settings.max_particles)
        planned.append((capacity, additional_transaction_bytes))
        suggestion = SimpleNamespace(
            key="preserve_simulation",
            label="Preserve Simulation",
            changes={"max_particles": 2048},
            estimated_bytes=1,
            budget_bytes=2,
        )
        blocked = capacity < 2048
        return SimpleNamespace(
            capacity_plan=SimpleNamespace(
                scene_signature=f"capacity-{capacity}",
                suggestions=(suggestion,) if blocked else (),
                blockers=(
                    (SimpleNamespace(code="PARTICLE_CAPACITY"),) if blocked else ()
                ),
            )
        )

    monkeypatch.setattr(sess._admission(), "_plan_scene", plan_scene)
    original = plan_scene(scene, SimpleNamespace(max_particles=1024), {}).capacity_plan
    sess.set_capacity_plan(scene, original, operation="REINITIALIZE")
    expected_signature = sess.capacity_plan_signature_for_scene(scene)
    initialized = []
    monkeypatch.setattr(
        bridge, "initialize_session", lambda actual: initialized.append(actual) or sess
    )
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda _op, width: {"RUNNING_MODAL"}
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "preserve_simulation"

    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert op.expected_scene_signature == expected_signature
    assert op.execute(context) == {"FINISHED"}
    assert planned[-1][0] == 1024
    assert planned[-1][1] == memory_safety.estimate_solver_bytes(sess.solver.settings)
    assert domain_settings.max_particles == 2048
    assert fs.max_particles == 111
    assert initialized == [scene]


def test_capacity_dialog_rechecks_same_scene_signature_before_mutation(monkeypatch):
    _install_bpy_stub(monkeypatch)
    bridge = _reload_module("fluidSim_warp_blender51.blender.scene_bridge")
    operators = _reload_module("fluidSim_warp_blender51.operators")
    suggestion = SimpleNamespace(
        key="safe",
        label="Safe",
        changes={"max_particles": 12},
        estimated_bytes=1,
        budget_bytes=2,
    )
    original = SimpleNamespace(
        scene_signature="scene-v1", suggestions=(suggestion,), blockers=()
    )
    changed = SimpleNamespace(
        scene_signature="scene-v2", suggestions=(suggestion,), blockers=()
    )
    fs = SimpleNamespace(max_particles=8, status="")
    scene = SimpleNamespace(fluidsim=fs)
    bridge.session().set_capacity_plan(scene, original)
    monkeypatch.setattr(operators._operator_runtime, "_bridge", lambda: bridge)
    context = SimpleNamespace(
        scene=scene,
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda _op, width: {"RUNNING_MODAL"}
        ),
    )
    op = operators.FLUIDSIM_OT_apply_capacity_suggestion()
    op.suggestion_key = "safe"
    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    monkeypatch.setattr(
        bridge,
        "refresh_capacity_plan",
        lambda actual: bridge.session().set_capacity_plan(actual, changed),
    )

    assert op.execute(context) == {"CANCELLED"}
    assert fs.max_particles == 8
    assert "changed" in fs.status.lower()


def test_status_message_error_is_heavier_than_warning(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")

    class _Rec:
        def __init__(self, alert=False):
            self.alert = alert
            self.rows = []
            self.labels = []
        def row(self, align=False):
            child = _Rec(self.alert)
            self.rows.append(child)
            return child
        def label(self, text="", icon="NONE"):
            self.labels.append({"text": text, "icon": icon, "alert": self.alert})

    def _all_labels(rec):
        found = list(rec.labels)
        for child in rec.rows:
            found.extend(_all_labels(child))
        return found

    warn = _Rec()
    ui_common.draw_status_message(warn, "low memory", "WARNING")
    err = _Rec()
    ui_common.draw_status_message(err, "disk full", "ERROR")

    warn_label = _all_labels(warn)[0]
    err_label = _all_labels(err)[0]

    assert warn_label["text"].startswith("Warning:")
    assert warn_label["alert"] is False
    assert err_label["text"].startswith("Error:")
    assert err_label["alert"] is True
    assert err_label["icon"] != warn_label["icon"]


def test_display_panel_exposes_hud_overlay_toggle(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    fs = SimpleNamespace(
        liquid_view_mode="PARTICLES",
        surface_enabled=False,
        show_surface=False,
        view_surface=False,
        show_particles=False,
        view_particles=True,
        whitewater_enabled=False,
        show_overlay=True,
        particle_display_fraction=1.0,
        particle_display_scale=1.0,
        particle_attribute_mode="NONE",
        surface_attribute_mode="NONE",
        show_whitewater=False,
        whitewater_output_mode="COMBINED",
        whitewater_display_fraction=1.0,
        whitewater_display_scale=1.0,
        whitewater_attribute_mode="NONE",
        liquid_preview_enabled=False,
    )
    panel = ui_scene.FLUIDSIM_PT_output_display()
    panel.layout = _Layout()
    active = []
    gated = ui_scene._gated

    def capture_gate(layout, enabled):
        active.append(enabled)
        return gated(layout, enabled)

    monkeypatch.setattr(ui_scene, "_gated", capture_gate)
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=fs)))
    assert "show_overlay" in panel.layout.props
    assert active[:2] == [False, True]


def test_attribute_toggles_are_drawn_on_the_domain_group(monkeypatch):
    """The per-attribute export toggles exist only on ``FLUIDSIM_PG_domain``.

    ``draw_property`` skips a field the data lacks, so drawing them on
    ``scene.fluidsim`` after the settings split drew nothing: every Scene and
    Physics attribute panel came up empty with no error.
    """
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")
    from fluidSim_warp_blender51.sim.attributes import OUTPUT_TOGGLE_NAMES

    toggles = {
        kind: {name for key, name in names.items()
               if not (kind == "whitewater" and key == "type")}
        for kind, names in OUTPUT_TOGGLE_NAMES.items()
    }
    domain_group = SimpleNamespace(
        export_attributes=True, surface_enabled=True, whitewater_enabled=True, **{
            name: False for names in toggles.values() for name in names})
    scene_group = SimpleNamespace(
        ui_mode="ADVANCED",
        liquid_view_mode="SURFACE_PARTICLES",
        show_whitewater=True,
        domain_object=SimpleNamespace(fluidsim_domain=domain_group),
    )
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim=scene_group))
    panels = {
        "surface": (ui_scene.FLUIDSIM_PT_attrs_surface,
                    ui_physics.FLUIDSIM_PT_physics_surface_output),
        "particles": (ui_scene.FLUIDSIM_PT_attrs_particles,
                      ui_physics.FLUIDSIM_PT_physics_particles_output),
        "whitewater": (ui_scene.FLUIDSIM_PT_attrs_whitewater,
                       ui_physics.FLUIDSIM_PT_physics_whitewater_output),
    }
    for kind, classes in panels.items():
        for cls in classes:
            panel = cls()
            panel.layout = _Layout()
            panel.draw(context)
            drawn = {call["name"] for call in panel.layout.prop_calls
                     if call["data"] is domain_group}
            assert drawn == toggles[kind], cls.__name__


class _GreyLayout:
    """Layout fake that records whether each prop was drawn greyed (`active`)."""

    def __init__(self, parent=None):
        self.parent = parent
        self.active = True
        self.states = parent.states if parent is not None else {}

    def _effective(self):
        return self.active and (self.parent is None or self.parent._effective())

    def prop(self, data, name, **_kwargs):
        self.states[name] = self._effective()

    def label(self, **_kwargs):
        return None

    def operator(self, *_args, **_kwargs):
        return SimpleNamespace()

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return lambda *_args, **_kwargs: _GreyLayout(self)


def _physics_output_context(**scene_values):
    domain = SimpleNamespace(
        export_attributes=True, surface_enabled=True, whitewater_enabled=True,
        ww_foam_advection=1.0, ww_bubble_drag=1.0, ww_spray_drag=1.0)
    for key in ("surface_enabled", "whitewater_enabled"):
        if key in scene_values:
            setattr(domain, key, scene_values.pop(key))
    values = dict(
        ui_mode="ADVANCED", liquid_view_mode="SURFACE_PARTICLES",
        show_whitewater=True, whitewater_output_mode="BOTH",
        domain_object=SimpleNamespace(fluidsim_domain=domain))
    values.update(scene_values)
    return SimpleNamespace(scene=SimpleNamespace(fluidsim=SimpleNamespace(**values)))


@pytest.mark.parametrize(("panel", "scene", "expected"), [
    ("surface", {"liquid_view_mode": "PARTICLES"},
     {"liquid_view_mode": True, "surface_material": False, "surface_attribute_mode": False}),
    ("surface", {"surface_enabled": False},
     {"surface_material": True, "surface_attribute_mode": False}),
    ("surface", {}, {"surface_material": True, "surface_attribute_mode": True}),
    ("particles", {"liquid_view_mode": "SURFACE"},
     {"liquid_view_mode": True, "particle_display_fraction": False, "particle_material": False}),
    ("particles", {}, {"particle_display_fraction": True, "particle_material": True}),
    ("whitewater", {"whitewater_enabled": False},
     {"show_whitewater": False, "whitewater_material": False}),
    ("whitewater", {"show_whitewater": False},
     {"show_whitewater": True, "whitewater_output_mode": False, "whitewater_material": True}),
    ("foam", {"whitewater_output_mode": "COMBINED"},
     {"whitewater_output_mode": True, "foam_material": False, "ww_foam_advection": True}),
    ("foam", {"whitewater_enabled": False},
     {"foam_material": False, "ww_foam_advection": False}),
    ("bubbles", {"show_whitewater": False},
     {"whitewater_display_fraction": False, "bubble_material": True, "ww_bubble_drag": True}),
    ("spray", {"whitewater_enabled": False}, {"spray_material": False, "ww_spray_drag": False}),
])
def test_physics_output_panels_grey_like_the_scene_tab(monkeypatch, panel, scene, expected):
    """Output-object panels in Physics follow the Scene tab's greying rules."""
    _install_bpy_stub(monkeypatch)
    _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")
    cls = getattr(ui_physics, f"FLUIDSIM_PT_physics_{panel}_output")
    instance = cls()
    instance.layout = _GreyLayout()
    instance.draw(_physics_output_context(**scene))
    drawn = instance.layout.states
    assert {name: drawn.get(name) for name in expected} == expected


def test_setup_scene_invoke_opens_mode_dialog(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    calls = []
    context = SimpleNamespace(
        window_manager=SimpleNamespace(
            invoke_props_dialog=lambda op: calls.append(op) or {"RUNNING_MODAL"}
        )
    )
    op = operators.FLUIDSIM_OT_setup_scene()
    assert op.invoke(context, None) == {"RUNNING_MODAL"}
    assert calls == [op]
    op.layout = _Layout()
    op.draw(context)
    assert "mode" in op.layout.props


def test_runtime_recovery_button_is_labeled_and_status_not_truncated(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", False, "no CUDA device"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "IDLE", "owns_scene": False, "label": "Idle", "icon": "PAUSE"})
    long_status = "Solver halted: " + "x" * 200
    fs = SimpleNamespace(status=long_status, stat_step_ms=0.0, stat_substeps=0,
                         stat_cfl_clamped=False)
    ctx = SimpleNamespace(scene=SimpleNamespace(fluidsim=fs))
    panel = ui_scene.FLUIDSIM_PT_scene_control()
    panel.layout = _Layout()
    panel.draw(ctx)
    probe_ops = [op for op in panel.layout.operators
                 if op["id"] == "fluidsim.refresh_runtime_probe"]
    assert probe_ops and probe_ops[0].get("text")
    joined = "".join(label["text"] for label in panel.layout.labels)
    assert long_status[-20:] in joined


def test_status_panel_names_the_loaded_build(monkeypatch):
    """A stale install or a dev checkout must be identifiable from the UI."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    from fluidSim_warp_blender51.version import VERSION_STRING

    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", True, "ready"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "IDLE", "owns_scene": False, "label": "Idle", "icon": "PAUSE"})
    fs = SimpleNamespace(status="", stat_step_ms=0.0, stat_substeps=0,
                         stat_cfl_clamped=False)
    panel = ui_scene.FLUIDSIM_PT_scene_control()
    panel.layout = _Layout()
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=fs)))
    joined = " ".join(label["text"] for label in panel.layout.labels)
    assert f"FluidSim {VERSION_STRING}" in joined
    assert "loaded from" in joined

    monkeypatch.setattr(ui_scene, "__package__", "bl_ext.user_default.fluidsim_warp.blender")
    assert ui_scene._build_identity() == f"FluidSim {VERSION_STRING} · installed extension"


def test_advanced_lifecycle_enables_step_buttons_when_runtime_ready(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", True, "ready"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "IDLE", "owns_scene": True,
                                       "label": "Idle", "icon": "PAUSE"})
    panel = ui_scene.FLUIDSIM_PT_scene_lifecycle()
    panel.layout = _Layout()
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=SimpleNamespace(status=""))))

    step_ops = [op for op in panel.layout.operators if op["id"] == "fluidsim.step"]
    assert len(step_ops) == 2 and all(op["enabled"] is True for op in step_ops)


def test_lifecycle_marks_release_and_reset_as_destructive(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", True, "ready"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "IDLE", "owns_scene": True,
                                       "label": "Idle", "icon": "PAUSE"})
    panel = ui_scene.FLUIDSIM_PT_scene_lifecycle()
    panel.layout = _Layout()
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=SimpleNamespace())))

    ops = {op["id"]: op for op in panel.layout.operators}
    assert "fluidsim.release" in ops
    assert "fluidsim.reset" in ops
    # Both destructive ops are drawn under a red-alert sub-layout.
    assert ops["fluidsim.release"]["alert"] is True
    assert ops["fluidsim.reset"]["alert"] is True


def test_lifecycle_offers_initialize_when_not_owning_scene(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", True, "ready"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "IDLE", "owns_scene": False,
                                       "label": "Idle", "icon": "PAUSE"})
    panel = ui_scene.FLUIDSIM_PT_scene_lifecycle()
    panel.layout = _Layout()
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=SimpleNamespace())))

    ops = {op["id"]: op for op in panel.layout.operators}
    assert "fluidsim.initialize" in ops
    # Constructive Initialize is not marked destructive.
    assert ops["fluidsim.initialize"]["alert"] is False
    # Nothing destructive is offered before the solver owns the scene.
    assert "fluidsim.release" not in ops and "fluidsim.reset" not in ops


def test_status_hub_is_read_only_with_live_strip(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")
    monkeypatch.setattr(ui_scene, "_runtime_ui_state",
                        lambda: (SimpleNamespace(), "cuda:0", True, "ready"))
    monkeypatch.setattr(ui_scene, "activity_ui_state",
                        lambda scene: {"id": "LIVE_PREVIEW", "owns_scene": True,
                                       "label": "Live Preview", "icon": "PLAY"})
    fs = SimpleNamespace(status="", height_error="",
                         stat_step_ms=12.5, stat_substeps=3, stat_cfl_clamped=True)
    panel = ui_scene.FLUIDSIM_PT_scene_control()
    panel.layout = _Layout()
    panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=fs)))

    labels = "".join(label["text"] for label in panel.layout.labels)
    # State name is shown.
    assert "Live Preview" in labels
    # Labeled runtime recovery (from Task 0.4) is retained.
    probe = [op for op in panel.layout.operators
             if op["id"] == "fluidsim.refresh_runtime_probe"]
    assert probe and probe[0].get("text")
    # Compact one-line step_ms · substeps · CFL strip.
    assert "·" in labels and "3" in labels and "12.5" in labels
    # No transport or lifecycle controls leak back into the read-only hub.
    op_ids = {op["id"] for op in panel.layout.operators}
    assert op_ids.isdisjoint({
        "fluidsim.toggle_live", "fluidsim.step", "fluidsim.reset",
        "fluidsim.release", "fluidsim.initialize",
    })


def test_settings_group_has_ui_mode_and_quality(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    assert {"BASIC", "ADVANCED"} <= {i[0] for i in properties.UI_MODE_ITEMS}
    assert {"DRAFT", "PREVIEW", "FINAL", "CUSTOM"} <= {i[0] for i in properties.QUALITY_ITEMS}
    ann = properties.FLUIDSIM_PG_scene.__annotations__
    assert "ui_mode" in ann and "quality" in ann


def test_properties_panels_ignore_ui_mode(monkeypatch):
    """Basic/Advanced trims the 3D View sidebar only.

    Every Properties panel, including the deep-config ones Basic used to hide,
    is listed in both modes so All Simulation Settings reaches every setting.
    """
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    def _ctx(ui_mode):
        return SimpleNamespace(
            scene=SimpleNamespace(
                fluidsim=split_settings(SimpleNamespace(
                    ui_mode=ui_mode,
                    surface_enabled=False,
                    whitewater_enabled=False,
                ))
            )
        )

    basic = _ctx("BASIC")
    adv = _ctx("ADVANCED")
    # Surface and whitewater children stay listed (greyed) while the feature is off.
    for cls in (
        ui_scene.FLUIDSIM_PT_scene_simulation,
        ui_scene.FLUIDSIM_PT_scene_capacity,
        ui_scene.FLUIDSIM_PT_surface_filters,
        ui_scene.FLUIDSIM_PT_whitewater_emission,
        ui_scene.FLUIDSIM_PT_whitewater_dynamics,
        ui_scene.FLUIDSIM_PT_output_attributes,
        ui_scene.FLUIDSIM_PT_scene_domain,
        ui_scene.FLUIDSIM_PT_scene_surface,
        ui_scene.FLUIDSIM_PT_scene_whitewater,
    ):
        assert cls.poll(basic) is True, cls.__name__
        assert cls.poll(adv) is True, cls.__name__


def test_advanced_sim_panels_require_an_authoritative_domain(monkeypatch):
    """Every simulation child owns its domain visibility contract.

    Blender normally combines a child panel with its parent's visibility, but
    direct panel calls and the Physics-context mirror invoke each source
    panel's own poll.  No child may therefore report itself visible when the
    authoritative domain settings owner is absent.
    """
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    inactive = SimpleNamespace(
        scene=SimpleNamespace(
            fluidsim=SimpleNamespace(ui_mode="ADVANCED", domain_object=None)
        )
    )
    domain_settings = _PermissiveSettings({})
    active = SimpleNamespace(
        scene=SimpleNamespace(
            fluidsim=SimpleNamespace(
                ui_mode="ADVANCED",
                domain_object=SimpleNamespace(fluidsim_domain=domain_settings),
            )
        )
    )
    basic = SimpleNamespace(
        scene=SimpleNamespace(
            fluidsim=SimpleNamespace(
                ui_mode="BASIC",
                domain_object=active.scene.fluidsim.domain_object,
            )
        )
    )
    children = tuple(
        cls for cls in ui_scene.DOMAIN_DRAW_SOURCE_CLASSES
        if getattr(cls, "bl_parent_id", "") == "FLUIDSIM_PT_scene_simulation"
    )

    assert len(children) == 11
    assert ui_scene.FLUIDSIM_PT_scene_simulation.poll(inactive) is False
    assert all(cls.poll(inactive) is False for cls in children)
    assert ui_scene.FLUIDSIM_PT_scene_simulation.poll(basic) is True
    assert all(cls.poll(basic) is True for cls in children)
    assert ui_scene.FLUIDSIM_PT_scene_simulation.poll(active) is True
    assert all(cls.poll(active) is True for cls in children)
    for cls in children:
        panel = cls()
        panel.layout = _Layout()
        panel.draw(active)
        assert panel.layout.prop_calls, f"{cls.__name__} drew no domain controls"
        assert all(
            call["data"] is domain_settings
            for call in panel.layout.prop_calls
        ), f"{cls.__name__} did not bind every control to the domain owner"


def test_basic_front_door_and_surrogates_are_present(monkeypatch):
    """The Setup front door exposes the two-tier switch, and each feature's
    headline control is drawn in Properties regardless of ui_mode."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    def _draw(cls, fs):
        panel = cls()
        panel.layout = _Layout()
        panel.draw(SimpleNamespace(scene=SimpleNamespace(fluidsim=split_settings(fs))))
        return panel.layout

    # Setup is the front door: the Interface (ui_mode) and Quality selectors sit
    # at the top so every user meets the two-tier switch first.
    setup = _draw(
        ui_scene.FLUIDSIM_PT_scene_setup,
        SimpleNamespace(
            ui_mode="BASIC", quality="PREVIEW", setup_mode="", product_preset="",
        ),
    )
    assert "ui_mode" in setup.props and "quality" in setup.props

    # Surface: the filter chain (incl. Smoothing) is its own always-listed child.
    surface = _draw(
        ui_scene.FLUIDSIM_PT_scene_surface,
        SimpleNamespace(surface_enabled=True, surface_smooth_iterations=1),
    )
    assert "surface_enabled" in surface.props

    # Whitewater: the parent holds on/off; Amount lives in the Emission child.
    whitewater = _draw(
        ui_scene.FLUIDSIM_PT_scene_whitewater,
        SimpleNamespace(whitewater_enabled=True, ww_emission_rate=1.0),
    )
    assert "whitewater_enabled" in whitewater.props
    emission = _draw(
        ui_scene.FLUIDSIM_PT_whitewater_emission,
        SimpleNamespace(whitewater_enabled=True, ww_emission_rate=1.0),
    )
    assert "ww_emission_rate" in emission.props

    # Outputs: the per-attribute toggles are Advanced, but Basic keeps the
    # Export Attributes master switch (domain-owned).
    outputs = _draw(
        ui_scene.FLUIDSIM_PT_scene_outputs,
        SimpleNamespace(
            liquid_view_mode="SURFACE",
            whitewater_enabled=False,
            show_whitewater=False,
            export_attributes=False,
        ),
    )
    assert "export_attributes" in outputs.props


def _authored_panel_classes(ui_scene):
    """Every authored Scene-tab panel draw source: the registered scene-owned
    panels plus the domain draw sources that now register only as Physics-tab
    mirrors.  The panel-surface contracts below cover both, as they did when all
    of them registered under Scene Properties."""
    return tuple(ui_scene.SCENE_PANEL_CLASSES) + tuple(
        ui_scene.DOMAIN_DRAW_SOURCE_CLASSES)


def _default_visible_scene_panels(ui_scene, context):
    """Scene panels shown on first open with nothing expanded — the literal
    "default visible surface" (spec §11).  A panel qualifies when its own poll
    and every ancestor's poll pass (Blender hides a child whose parent is hidden)
    AND neither it nor any ancestor is DEFAULT_CLOSED (a collapsed panel shows
    none of its properties until the user opens it).  This excludes the operational
    Cache/Diagnostics clusters and the deep-config panels that sit one expand
    away, leaving exactly the knobs a fresh Basic scene renders immediately."""
    panels = _authored_panel_classes(ui_scene)
    by_id = {cls.bl_idname: cls for cls in panels}
    visible = []
    for cls in panels:
        node = cls
        ok = True
        for _ in range(20):
            if node is None:
                break
            if not node.poll(context) or "DEFAULT_CLOSED" in getattr(node, "bl_options", set()):
                ok = False
                break
            parent_id = getattr(node, "bl_parent_id", "")
            node = by_id.get(parent_id) if parent_id else None
        if ok:
            visible.append(cls)
    return visible


def test_basic_and_advanced_draw_the_same_properties_surface(monkeypatch):
    """Properties is the All Simulation Settings surface, so Basic trims nothing.

    Enumerate every Scene panel a fresh scene renders on first open (ancestor-poll
    aware, collapsed panels excluded) against a fully-populated fresh domain, and
    require Basic and Advanced to draw exactly the same properties.  (The old D2
    25-property Basic budget now applies to the 3D View sidebar only.)"""
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    # A fresh scene and domain populated from every declared default.
    # properties.py uses `from __future__ import annotations`, so the class
    # annotations are source strings; evaluate each in the module namespace
    # (where the bpy-stub prop constructors return their `default=`) to recover
    # the real out-of-box value.
    def _defaults(settings_cls):
        group = SimpleNamespace()
        for name, annotation in settings_cls.__annotations__.items():
            try:
                setattr(group, name, eval(annotation, vars(properties)))
            except Exception:  # noqa: BLE001 - a value we can't resolve isn't a default we drew
                pass
        return group

    fs = _defaults(properties.FLUIDSIM_PG_scene)
    fs.domain_object = SimpleNamespace(
        fluidsim_domain=_defaults(properties.FLUIDSIM_PG_domain))
    fs.ui_mode = "BASIC"

    # Deterministic operational state so the always-on Transport/Lifecycle/Status
    # panels draw without touching the GPU runtime or the scene bridge.
    monkeypatch.setattr(
        ui_scene, "activity_ui_state",
        lambda scene: {"id": "IDLE", "owns_scene": False, "label": "Idle", "icon": "PAUSE"},
    )
    monkeypatch.setattr(
        ui_scene, "_runtime_ui_state",
        lambda: (SimpleNamespace(), "cuda:0", True, "ready"),
    )
    monkeypatch.setattr(ui_scene, "pending_ui_state", lambda scene: {"action": "NONE"})
    fake_bridge = types.ModuleType("fluidSim_warp_blender51.blender.scene_bridge")
    fake_bridge.current_error = lambda scene: ""
    fake_bridge.capacity_plan_for_scene = lambda scene: None
    fake_bridge.session = lambda: SimpleNamespace(
        benchmark_result=None, profiler=None, owns_scene=lambda scene: False)
    monkeypatch.setitem(
        sys.modules, "fluidSim_warp_blender51.blender.scene_bridge", fake_bridge
    )

    def _surface(ui_mode):
        fs.ui_mode = ui_mode
        context = SimpleNamespace(scene=SimpleNamespace(fluidsim=fs))
        visible = _default_visible_scene_panels(ui_scene, context)
        root = _Layout()
        for cls in visible:
            panel = cls()
            panel.layout = root
            panel.draw(context)
        return {cls.bl_idname for cls in visible}, set(root.props)

    basic_ids, basic_props = _surface("BASIC")
    advanced_ids, advanced_props = _surface("ADVANCED")
    assert "FLUIDSIM_PT_scene_setup" in basic_ids and "FLUIDSIM_PT_scene_domain" in basic_ids
    assert basic_ids == advanced_ids
    assert basic_props == advanced_props


def test_settings_and_role_fields_declare_descriptions(monkeypatch):
    """§7 tooltip gate: every user-facing scene/domain settings property and
    the object ``role`` selector must define a non-empty ``description=`` so
    Blender renders a hover tooltip.  No field is exempt.

    properties.py uses ``from __future__ import annotations``, so each entry in
    ``__annotations__`` is the prop-call *source string*; parse it and require a
    non-empty string-literal ``description`` keyword.  A non-literal description
    (a computed expression) is treated as unverifiable and therefore failing --
    the gate wants a human-readable constant.
    """
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")

    exempt = set()

    def _literal_description(annotation_src):
        node = ast.parse(annotation_src, mode="eval").body
        if not isinstance(node, ast.Call):
            return None
        for keyword in node.keywords:
            if keyword.arg != "description":
                continue
            value = keyword.value
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                return value.value
            return None
        return None

    targets = {
        **properties.FLUIDSIM_PG_scene.__annotations__,
        **properties.FLUIDSIM_PG_domain.__annotations__,
    }
    targets["role"] = properties.FLUIDSIM_PG_object.__annotations__["role"]

    missing = sorted(
        name
        for name, annotation in targets.items()
        if name not in exempt
        and not (_literal_description(annotation) or "").strip()
    )
    assert not missing, f"fields missing a non-empty description=: {missing}"


def test_draw_readout_grid_emits_labels_not_props(monkeypatch):
    """D4 readout helper: a read-only telemetry grid is drawn as *labels*, never
    as ``prop()`` controls (readbacks are not editable).  Missing attributes are
    skipped -- the same compatibility tolerance ``draw_property_grid`` gives -- and
    the box header defaults to "Readouts" but accepts a per-group title."""
    _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")

    layout = _Layout()
    data = SimpleNamespace(
        stat_particles=1234,
        stat_cfl_clamped=True,
        stat_substep_limiter="CAPILLARY",
    )
    ui_common.draw_readout_grid(
        layout,
        data,
        (
            ("stat_particles", "Particles"),
            ("stat_cfl_clamped", "CFL Clamped"),
            ("stat_substep_limiter", "Selected Limiter"),
            ("stat_absent", "Absent"),  # not on ``data`` -> skipped, no crash
        ),
        title="Runtime",
    )

    # Readbacks are labels, never editable properties.
    assert layout.props == []
    assert layout.prop_calls == []

    texts = [item["text"] for item in layout.labels]
    assert "Runtime" in texts          # box header uses the supplied title
    assert "Particles" in texts        # key label
    assert "1234" in texts             # int value label
    assert "CFL Clamped" in texts
    assert "Yes" in texts              # bool rendered human-readably
    assert "CAPILLARY" in texts        # enum/string value passthrough
    assert "Absent" not in texts       # a missing attribute draws nothing

    # Default header when no title is supplied.
    default_layout = _Layout()
    ui_common.draw_readout_grid(
        default_layout, data, (("stat_particles", "Particles"),)
    )
    assert "Readouts" in [item["text"] for item in default_layout.labels]


def _diagnostics_subtree_ids(ui_scene):
    """Ids of every Scene panel whose ancestor chain reaches Diagnostics."""
    panels = _authored_panel_classes(ui_scene)
    by_id = {cls.bl_idname: cls for cls in panels}
    under = set()
    for cls in panels:
        node = cls
        for _ in range(20):
            if node is None:
                break
            if node.bl_idname == "FLUIDSIM_PT_scene_diagnostics":
                under.add(cls.bl_idname)
                break
            parent_id = getattr(node, "bl_parent_id", "")
            node = by_id.get(parent_id) if parent_id else None
    return under


def _stat_property_renders(draw_func):
    """`stat_*` names a panel draws as a *property* readback -- via
    ``layout.prop(data, "stat_...")`` or a ``stat_*`` handed to
    ``draw_property_grid`` / ``draw_readout_grid``.  A ``stat_*`` read into a
    synthesized *label* (e.g. the Status heartbeat's ``getattr``/f-string) is a
    summary string, not a readback field, and is intentionally not matched."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(draw_func)))
    hits = []

    def _literal_stats(node):
        found = []
        for elt in getattr(node, "elts", ()):
            if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                if elt.value.startswith("stat_"):
                    found.append(elt.value)
            elif isinstance(elt, ast.Tuple) and elt.elts:  # (name, label) pairs
                first = elt.elts[0]
                if (
                    isinstance(first, ast.Constant)
                    and isinstance(first.value, str)
                    and first.value.startswith("stat_")
                ):
                    found.append(first.value)
        return found

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        fname = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        if fname == "prop" and len(node.args) >= 2:
            arg = node.args[1]
            if (
                isinstance(arg, ast.Constant)
                and isinstance(arg.value, str)
                and arg.value.startswith("stat_")
            ):
                hits.append(arg.value)
        elif fname in {"draw_property_grid", "draw_readout_grid"}:
            for arg in node.args:
                if isinstance(arg, ast.Tuple):
                    hits.extend(_literal_stats(arg))
    return hits


def test_no_control_panel_renders_a_stat_readback(monkeypatch):
    """Success criterion (spec §11): read-only ``stat_*`` telemetry is
    consolidated into the Diagnostics cluster.  Every Scene panel *outside* the
    Diagnostics subtree must not render a ``stat_*`` as a property readback.  The
    physics-workspace mirrors derive their draw from these scene sources, so a
    clean scene surface keeps the mirrored surface clean too."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    diagnostics = _diagnostics_subtree_ids(ui_scene)
    offenders = {}
    for cls in _authored_panel_classes(ui_scene):
        if cls.bl_idname in diagnostics:
            continue
        stats = _stat_property_renders(cls.draw)
        if stats:
            offenders[cls.bl_idname] = stats
    assert not offenders, f"control panels still rendering stat_* readbacks: {offenders}"


def test_diagnostics_telemetry_consolidates_readouts(monkeypatch):
    """The relocated telemetry lands in the Diagnostics cluster and surfaces the
    runtime / capillary / whitewater-admission stats as labels (not props).  The
    stable ``FLUIDSIM_PT_scene_runtime_stats`` id is preserved (the GUI-acceptance
    gate resolves the panel by that id) but now parents under Diagnostics, and the
    standalone whitewater ``Admission Status`` control panel is gone."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    by_id = {cls.bl_idname: cls for cls in _authored_panel_classes(ui_scene)}
    assert "FLUIDSIM_PT_whitewater_stats" not in by_id
    telemetry = by_id["FLUIDSIM_PT_scene_runtime_stats"]
    assert telemetry.bl_parent_id == "FLUIDSIM_PT_scene_diagnostics"

    fs = SimpleNamespace(
        stat_particles=4321,
        stat_voxels=10,
        stat_whitewater=3,
        stat_step_ms=4.5,
        stat_substeps=2,
        stat_cfl_clamped=False,
        stat_capillary_dt=0.001,
        stat_capillary_substeps_required=3,
        stat_substep_limiter="CAPILLARY",
        stat_capillary_clamped=True,
        stat_surface_tension_message="",
        stat_native_solver_message="",
        stat_whitewater_foam=1,
        stat_whitewater_bubbles=1,
        stat_whitewater_spray=1,
        stat_whitewater_invalid_types=0,
        stat_whitewater_required=5,
        stat_whitewater_admitted=7,
        stat_whitewater_dropped=2,
        stat_whitewater_policy="CLAMP",
        stat_whitewater_status="DROPPED",
    )
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim=fs))
    root = _Layout()
    panel = telemetry()
    panel.layout = root
    panel.draw(context)

    assert not any(str(name).startswith("stat_") for name in root.props)
    texts = [item["text"] for item in root.labels]
    assert "4321" in texts        # runtime particle count
    assert "CAPILLARY" in texts   # capillary limiter readback
    assert "7" in texts           # whitewater admitted count


def test_surface_filters_chunked_into_labeled_boxes(monkeypatch):
    """D9: the Advanced surface Filters panel presents the four post-process
    passes (filter / dilate / erode / smooth) as four labeled ``box()`` sections
    instead of a flat ten-prop list.  Each pass's controls live entirely inside
    one box, the four boxes are distinct, and every box carries a header naming
    its pass."""
    _install_bpy_stub(monkeypatch)
    ui_scene = _reload_module("fluidSim_warp_blender51.blender.ui_scene")

    fs = SimpleNamespace(
        surface_enabled=True,
        surface_filter_type="MEDIAN",
        surface_filter_iterations=1,
        surface_filter_strength=1.0,
        surface_dilate_iterations=1,
        surface_dilate_strength=1.0,
        surface_erode_iterations=1,
        surface_erode_strength=1.0,
        surface_smooth_type="LAPLACIAN",
        surface_smooth_iterations=1,
        surface_smooth_strength=1.0,
        surface_smooth_preserve_splashes=0.5,
        surface_detail_enabled=True,
        surface_detail_neighbor_radius=2.0,
        surface_detail_max_stretch=4.0,
        surface_detail_flatten=0.5,
        surface_waves_enabled=True,
        surface_waves_detail=0.5,
        surface_waves_strength=1.0,
        surface_waves_damping=1.5,
        surface_sheet_detail_enabled=True,
        surface_sheet_detail_split=8,
        surface_sheet_detail_thin=0.35,
        surface_sheet_detail_max_age=2.0,
    )
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim=split_settings(fs)))
    root = _Layout()
    panel = ui_scene.FLUIDSIM_PT_surface_filters()
    panel.layout = root
    panel.draw(context)

    pass_props = {
        "filter": {
            "surface_filter_type",
            "surface_filter_iterations",
            "surface_filter_strength",
        },
        "dilate": {"surface_dilate_iterations", "surface_dilate_strength"},
        "erode": {"surface_erode_iterations", "surface_erode_strength"},
        "smooth": {
            "surface_smooth_type",
            "surface_smooth_iterations",
            "surface_smooth_strength",
            "surface_smooth_preserve_splashes",
        },
        "sharp": {
            "surface_detail_enabled",
            "surface_detail_neighbor_radius",
            "surface_detail_max_stretch",
            "surface_detail_flatten",
        },
        "waves": {
            "surface_waves_enabled",
            "surface_waves_detail",
            "surface_waves_strength",
            "surface_waves_damping",
        },
        "sheet": {
            "surface_sheet_detail_enabled",
            "surface_sheet_detail_split",
            "surface_sheet_detail_thin",
            "surface_sheet_detail_max_age",
        },
    }
    scope_of = {}
    for entry in root.prop_scopes:
        scope_of.setdefault(entry["name"], entry["boxes"])

    # Each pass lives entirely inside one (non-empty) box scope.
    pass_scopes = {}
    for name, members in pass_props.items():
        scopes = {scope_of[p] for p in members if p in scope_of}
        assert len(scopes) == 1, f"{name} pass split across boxes: {scopes}"
        (scope,) = scopes
        assert scope, f"{name} pass not wrapped in a box()"
        pass_scopes[name] = scope

    # The four passes, Sharp Surfacing, Surface Waves and Sheet Detail
    # occupy seven boxes.
    assert len(set(pass_scopes.values())) == 7, "passes must occupy distinct boxes"

    # Every box carries a header label naming its pass.
    texts = [item["text"].lower() for item in root.labels]
    for header in ("filter", "dilate", "erode", "smooth", "sharp surfacing",
                   "surface waves", "sheet detail"):
        assert any(header in t for t in texts), f"missing '{header}' box header"


def _effect_authoring_context(*, authoring: bool, item):
    """A context whose add-on preference gates custom-effect authoring."""
    prefs = SimpleNamespace(device="cuda:7", enable_effect_authoring=authoring)
    stack = SimpleNamespace(items=[item], active_index=0)
    return SimpleNamespace(
        scene=SimpleNamespace(fluidsim_effects=stack),
        preferences=SimpleNamespace(
            addons={"fluidSim_warp_blender51": SimpleNamespace(preferences=prefs)}
        ),
    )


def test_warp_code_workspace_gated_by_authoring_pref(monkeypatch):
    """D9: the Warp-code authoring workspace is developer-only -- its panel polls
    False unless the ``enable_effect_authoring`` preference is on.  The
    artist-facing Custom Effects panel (which hosts the effect-stack UIList) stays
    available regardless of that preference."""
    _install_bpy_stub(monkeypatch)
    effect_workspace = _reload_module(
        "fluidSim_warp_blender51.blender.effect_workspace"
    )
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")

    item = SimpleNamespace(
        kernels=[SimpleNamespace()],
        instance_id="effect-1",
        trust_state="UNTRUSTED_IMPORTED",
    )

    off = _effect_authoring_context(authoring=False, item=item)
    assert effect_workspace.FLUIDSIM_PT_effect_warp_code.poll(off) is False
    # The stack-hosting artist panel is never gated by the developer preference.
    assert effect_ui.FLUIDSIM_PT_custom_effects.poll(off) is True

    on = _effect_authoring_context(authoring=True, item=item)
    assert effect_workspace.FLUIDSIM_PT_effect_warp_code.poll(on) is True


def test_add_effect_enum_items_stay_referenced_after_return(monkeypatch, tmp_path):
    """B74: Blender does not copy dynamic enum strings; Python must retain them."""
    _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")
    monkeypatch.setattr(effect_ui.effect_library, "user_library_path", lambda: tmp_path)
    definition = SimpleNamespace(
        effect_id="vortex", name="Vortex", summary="Spin liquid",
        cost_hint="low",
    )
    snapshot = SimpleNamespace(
        library=SimpleNamespace(definitions=lambda: (definition,))
    )
    monkeypatch.setattr(effect_ui.effect_library, "library_snapshot", lambda: snapshot)

    first = effect_ui._effect_items(None, None)
    assert first == [("vortex", "Vortex", "Spin liquid  Cost: Low")]
    assert effect_ui._EFFECT_ITEMS is first
    second = effect_ui._effect_items(None, None)
    assert effect_ui._EFFECT_ITEMS is second


def test_effect_packages_drawer_scans_the_library_once_until_it_changes(
        monkeypatch, tmp_path):
    """P16: the drawer scanned every package twice per redraw (diagnostics,
    then the installed check); it now reuses one snapshot until a package
    file changes."""
    _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")
    library = effect_ui.effect_library
    installed = SimpleNamespace(
        path=tmp_path / "user.fseffect",
        definition=SimpleNamespace(effect_id="user.swirl"))
    scans = []

    def snapshot():
        scans.append("snapshot")
        return SimpleNamespace(diagnostics=(), installed=(installed,))

    def entries():
        scans.append("entries")
        return (installed,), ()

    monkeypatch.setattr(library, "library_snapshot", snapshot)
    monkeypatch.setattr(library, "installed_user_entries", entries)
    monkeypatch.setattr(library, "user_library_path", lambda: tmp_path)
    monkeypatch.setattr(effect_ui, "_active_effect", lambda _scene: SimpleNamespace())
    monkeypatch.setattr(
        effect_ui, "_definition_from_pg",
        lambda _item: SimpleNamespace(built_in=False, effect_id="user.swirl"))
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim_effects=SimpleNamespace()))

    def draw():
        panel = effect_ui.FLUIDSIM_PT_effect_packages()
        panel.layout = _Layout()
        panel.draw(context)
        return {op["id"] for op in panel.layout.operators}

    for _ in range(3):
        assert "fluidsim.effect_delete_installed" in draw()
    assert scans == ["snapshot"]

    (tmp_path / "other.fseffect").write_text("{}", encoding="utf-8")
    draw()
    assert scans == ["snapshot", "snapshot"]


def test_add_effect_cancels_cleanly_when_the_package_vanished(monkeypatch):
    """B79: an effect removed between search and execute is a controlled cancel."""
    _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")

    class _Library:
        def get(self, effect_id):
            raise KeyError(f"unknown effect {effect_id!r}")

    monkeypatch.setattr(effect_ui.effect_library, "combined_library", _Library)
    added = []
    monkeypatch.setattr(
        effect_ui.effects, "add_instance_to_scene",
        lambda *args: added.append(args))
    reports = []
    operator = effect_ui.FLUIDSIM_OT_effect_add()
    operator.effect_id = "user.removed_effect"
    operator.report = lambda level, message: reports.append((level, message))
    stack = SimpleNamespace(items=[], selected_library_effect="")
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim_effects=stack))

    assert operator.execute(context) == {"CANCELLED"}
    assert not added
    assert reports and reports[-1][0] == {"ERROR"}
    assert "user.removed_effect" in reports[-1][1]


@pytest.mark.parametrize("mode", ["OBJECT", "EDIT_MESH"])
def test_create_controller_completes_in_any_object_mode(monkeypatch, mode):
    """B79: Edit Mode must not leave a linked, assigned controller after a raise."""
    fake_bpy = _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")

    class _Vec(SimpleNamespace):
        pass

    class _Controller(dict):
        def __init__(self, name):
            super().__init__()
            self.name = name
            self.selected = False
            self.matrix_world = SimpleNamespace(translation=None)

        def select_set(self, value):
            self.selected = value

    def _select_all(action):
        # bpy.ops.object.select_all polls ED_operator_objectmode.
        if mode != "OBJECT":
            raise RuntimeError("Operator bpy.ops.object.select_all.poll() failed")
        for obj in objects.selected:
            obj.select_set(False)

    fake_bpy.data = SimpleNamespace(
        objects=SimpleNamespace(new=lambda name, _data: _Controller(name)))
    fake_bpy.ops = SimpleNamespace(object=SimpleNamespace(select_all=_select_all))
    monkeypatch.setattr(effect_ui.effects, "refresh_stack_state", lambda _scene: None)

    edited = _Controller("Edited Mesh")
    edited.selected = True
    edited.matrix_world.translation = (1.0, 2.0, 3.0)
    objects = SimpleNamespace(active=edited, selected=[edited])
    linked = []
    parameter = SimpleNamespace(key="controller", kind="OBJECT", object_value=None)
    item = SimpleNamespace(
        parameters=[parameter], display_name="Vortex", effect_id="vortex",
        instance_id="effect-1")
    scene = SimpleNamespace(
        fluidsim_effects=SimpleNamespace(items=[item], active_index=0),
        collection=SimpleNamespace(objects=SimpleNamespace(link=linked.append)))
    context = SimpleNamespace(
        scene=scene, mode=mode, collection=None, object=edited,
        view_layer=SimpleNamespace(objects=objects))
    operator = effect_ui.FLUIDSIM_OT_effect_create_controller()
    operator.parameter_key = "controller"
    operator.report = lambda *_args: None

    assert operator.execute(context) == {"FINISHED"}
    controller = parameter.object_value
    assert linked == [controller]
    if mode == "OBJECT":
        assert objects.active is controller and controller.selected
        assert edited.selected is False
    else:
        # Edit Mode keeps the edited object active; the controller is ready.
        assert objects.active is edited


_EFFECT_LIST_OPERATORS = (
    "FLUIDSIM_OT_effect_duplicate",
    "FLUIDSIM_OT_effect_move",
    "FLUIDSIM_OT_effect_toggle_mute",
    "FLUIDSIM_OT_effect_toggle_solo",
)


@pytest.mark.parametrize("name", _EFFECT_LIST_OPERATORS)
def test_effect_list_buttons_grey_with_a_reason_on_an_empty_stack(monkeypatch, name):
    """Duplicate/Move/Mute/Solo must not be live buttons that cancel silently."""
    _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")
    cls = getattr(effect_ui, name)
    empty = SimpleNamespace(scene=SimpleNamespace(
        fluidsim_effects=SimpleNamespace(items=[], active_index=0)))
    cls._poll_message = ""
    assert cls.poll(empty) is False
    assert cls._poll_message == "Add an effect first"
    filled = SimpleNamespace(scene=SimpleNamespace(
        fluidsim_effects=SimpleNamespace(items=[SimpleNamespace()], active_index=0)))
    assert cls.poll(filled) is True

    reports = []
    operator = cls()
    operator.direction = "UP"
    operator.report = lambda level, message: reports.append((level, message))
    assert operator.execute(empty) == {"CANCELLED"}
    assert reports, f"{name} cancelled without telling the artist why"


@pytest.mark.parametrize(("direction", "edge"), [("UP", "top"), ("DOWN", "bottom")])
def test_effect_move_past_the_end_says_why(monkeypatch, direction, edge):
    _install_bpy_stub(monkeypatch)
    effect_ui = _reload_module("fluidSim_warp_blender51.blender.effect_ui")
    stack = SimpleNamespace(items=[SimpleNamespace()], active_index=0)
    reports = []
    operator = effect_ui.FLUIDSIM_OT_effect_move()
    operator.direction = direction
    operator.report = lambda level, message: reports.append((level, message))
    assert operator.execute(SimpleNamespace(scene=SimpleNamespace(fluidsim_effects=stack))) == {"CANCELLED"}
    assert reports == [({"INFO"}, f"The effect is already at the {edge} of the stack")]


def test_session_trust_suppresses_reprompt_within_a_session(monkeypatch):
    """D9: an opted-in author can trust their own kernel edits for the session so
    the Review & Trust dialog does not re-prompt on every edit.  Session trust is
    scoped to the exact instance (no leak to siblings), never trumps an already
    trusted state, and -- because the SHA gate stays -- a drifted digest is
    flagged as re-trust-pending rather than silently executed."""
    _install_bpy_stub(monkeypatch)
    effect_workspace = _reload_module(
        "fluidSim_warp_blender51.blender.effect_workspace"
    )
    from fluidSim_warp_blender51.sim.effects.enums import TrustState

    untrusted = SimpleNamespace(
        instance_id="effect-1", trust_state=TrustState.UNTRUSTED_IMPORTED.value
    )
    sibling = SimpleNamespace(
        instance_id="effect-2", trust_state=TrustState.UNTRUSTED_IMPORTED.value
    )
    trusted = SimpleNamespace(
        instance_id="effect-3", trust_state=TrustState.LOCAL_TRUSTED.value
    )

    # Default: an untrusted digest still demands the Review & Trust prompt.
    assert effect_workspace.reprompt_trust_required(untrusted) is True
    assert effect_workspace.session_retrust_pending(untrusted) is False

    # Opting the instance into session trust suppresses the re-prompt for it...
    effect_workspace.set_session_trust(untrusted, True)
    assert effect_workspace.session_trust_enabled(untrusted) is True
    assert effect_workspace.reprompt_trust_required(untrusted) is False
    replacement = SimpleNamespace(instance_id="effect-1", trust_state=TrustState.UNTRUSTED_IMPORTED.value)
    assert effect_workspace.reprompt_trust_required(replacement) is True
    scene = SimpleNamespace(fluidsim_effects=SimpleNamespace(items=[replacement]))
    calls = []
    monkeypatch.setattr(effect_workspace.effects, "trust_effect", lambda *args: calls.append(args))
    assert effect_workspace.apply_session_trust(scene) == 0
    assert calls == []
    untrusted.id_data = object()
    assert effect_workspace.session_trust_enabled(untrusted) is False
    del untrusted.id_data
    # ...but the SHA gate stays: the drifted digest is flagged, not auto-run.
    assert effect_workspace.session_retrust_pending(untrusted) is True
    # Scope is per-instance: the sibling still needs the prompt.
    assert effect_workspace.reprompt_trust_required(sibling) is True

    # An already-trusted effect never needs a prompt, session trust or not.
    assert effect_workspace.reprompt_trust_required(trusted) is False
    assert effect_workspace.session_retrust_pending(trusted) is False

    effect_workspace._clear_session_trust_on_load(None)
    assert effect_workspace.session_trust_enabled(untrusted) is False
    effect_workspace.set_session_trust(untrusted, False)
    assert effect_workspace.session_trust_enabled(untrusted) is False
    assert effect_workspace.reprompt_trust_required(untrusted) is True



# ---------------------------------------------------------------------------
# Viewport header surfaces: the FluidSim popover and the workspace button.
# ---------------------------------------------------------------------------


class _FakeArea:
    """An editor area whose ``type`` assignment rebuilds its space, like Blender."""

    def __init__(self, kind, width, height):
        self.width = width
        self.height = height
        self.ui_type = kind
        self.type_changes = []
        self._type = kind
        self.spaces = [SimpleNamespace(type=kind, show_region_ui=False)]

    @property
    def type(self):
        return self._type

    @type.setter
    def type(self, value):
        self._type = value
        self.type_changes.append(value)
        self.spaces = [SimpleNamespace(type=value, show_region_ui=False)]


class _FakeWorkspaces(list):
    def get(self, name):
        return next((item for item in self if item.name == name), None)


class _FakeHeader:
    def __init__(self):
        self.funcs = []

    def append(self, func):
        self.funcs.append(func)

    def remove(self, func):
        self.funcs.remove(func)  # ValueError when absent, as an over-eager caller sees


_DEFAULT_LAYOUT_AREAS = (
    ("VIEW_3D", 1500, 900),
    ("OUTLINER", 300, 200),
    ("PROPERTIES", 300, 600),
)


def _fake_workspace(name, specs):
    return SimpleNamespace(
        name=name,
        object_mode="SCULPT",
        screens=[SimpleNamespace(areas=[_FakeArea(*spec) for spec in specs])],
    )


def _header_env(
    monkeypatch, *, header=True, area_specs=_DEFAULT_LAYOUT_AREAS, duplicate="ok"
):
    """bpy doubles + freshly imported panels/stages/header modules."""
    fake_bpy = _install_bpy_stub(monkeypatch)
    registered = []
    fake_bpy.utils = SimpleNamespace(
        register_class=registered.append,
        unregister_class=lambda cls: registered.remove(cls),
    )
    header_type = _FakeHeader() if header else None
    if header_type is not None:
        fake_bpy.types.VIEW3D_HT_header = header_type
    layout = _fake_workspace("Layout", area_specs)
    workspaces = _FakeWorkspaces([layout])
    calls = []

    def _duplicate():
        calls.append("duplicate")
        if duplicate == "cancel":
            return {"CANCELLED"}
        if duplicate == "ok":
            workspaces.append(_fake_workspace("Layout.001", area_specs))
        return {"FINISHED"}

    fake_bpy.ops = SimpleNamespace(workspace=SimpleNamespace(duplicate=_duplicate))
    fake_bpy.data = SimpleNamespace(workspaces=workspaces)
    panels = _reload_module("fluidSim_warp_blender51.panels")
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    ui_header = _reload_module("fluidSim_warp_blender51.blender.ui_header")
    return SimpleNamespace(
        bpy=fake_bpy,
        panels=panels,
        ui_stages=ui_stages,
        ui_header=ui_header,
        header=header_type,
        registered=registered,
        layout=layout,
        workspaces=workspaces,
        window=SimpleNamespace(workspace=layout),
        calls=calls,
    )


def _draw_header_popover(
    monkeypatch,
    *,
    with_domain=True,
    runtime_ready=True,
    state_id="IDLE",
    owns_scene=False,
    pending_action="NONE",
    workspace_name="Layout",
    **domain_overrides,
):
    env = _header_env(monkeypatch)
    monkeypatch.setattr(
        env.ui_header,
        "activity_ui_state",
        lambda _scene: {
            "id": state_id,
            "label": "Idle",
            "icon": "INFO",
            "owns_scene": owns_scene,
        },
    )
    monkeypatch.setattr(
        env.ui_header,
        "runtime_ui_state",
        lambda: (runtime_ready, "CUDA ready" if runtime_ready else "no CUDA"),
    )
    monkeypatch.setattr(
        env.panels,
        "pending_ui_state",
        lambda _scene: {"action": pending_action, "summary": "Edits pending"},
    )
    context, scene_settings, domain_settings = _stage_context(
        with_domain=with_domain, **domain_overrides
    )
    context.workspace = SimpleNamespace(name=workspace_name)
    context.screen = SimpleNamespace(is_animation_playing=False)
    panel = env.ui_header.FLUIDSIM_PT_header_popover()
    panel.layout = _Layout()
    panel.draw(context)
    return env, panel.layout, scene_settings, domain_settings


def test_header_popover_is_a_viewport_header_popover_and_registers_with_its_button(
    monkeypatch,
):
    env = _header_env(monkeypatch)
    ui_header = env.ui_header
    popover = ui_header.FLUIDSIM_PT_header_popover
    assert popover.bl_space_type == "VIEW_3D"
    assert popover.bl_region_type == "HEADER"
    assert popover.bl_idname == "FLUIDSIM_PT_header_popover"
    assert ui_header.CLASSES == (ui_header.FLUIDSIM_OT_open_workspace, popover)

    context, _scene, _domain = _stage_context()
    assert popover.poll(context)
    assert not popover.poll(SimpleNamespace(scene=SimpleNamespace()))
    assert not popover.poll(SimpleNamespace(scene=None))

    layout = _Layout()
    ui_header.draw_header_button(SimpleNamespace(layout=layout), context)
    assert layout.popovers == [
        {"panel": popover.bl_idname, "text": "FluidSim", "icon": "MOD_FLUIDSIM"}
    ]

    ui_header.register()
    assert env.header.funcs == [ui_header.draw_header_button]
    assert env.registered == list(ui_header.CLASSES)
    ui_header.unregister()
    assert env.header.funcs == []
    assert env.registered == []
    ui_header.unregister()  # a second unregister must be harmless


def test_header_button_register_tolerates_a_build_without_the_header_type(monkeypatch):
    env = _header_env(monkeypatch, header=False)
    env.ui_header.register()
    assert env.registered == list(env.ui_header.CLASSES)
    env.ui_header.unregister()
    assert env.registered == []


def test_header_popover_draws_the_stage_controls_bound_to_their_owners(monkeypatch):
    """Same drawings as the sidebar: quality + every Simulate control, same owners."""
    env, layout, scene_settings, domain_settings = _draw_header_popover(
        monkeypatch,
        viscosity_enabled=True,
        surface_tension_enabled=True,
        use_scene_gravity=False,
    )
    drawn = {call["name"]: call["data"] for call in layout.prop_calls}
    assert set(drawn) == {"quality", *env.ui_stages.SIMULATE_PROPS}
    assert drawn["quality"] is scene_settings
    for name in env.ui_stages.SIMULATE_PROPS:
        assert drawn[name] is domain_settings, name

    context, *_ = _stage_context(
        viscosity_enabled=True, surface_tension_enabled=True, use_scene_gravity=False
    )
    simulate = _draw_stage(env.ui_stages.FLUIDSIM_STAGE_PT_simulate, context)
    for name, call_data in {c["name"]: c["data"] for c in simulate.prop_calls}.items():
        assert type(call_data) is type(drawn[name]), name

    operators = {op["id"] for op in layout.operators}
    assert {"screen.animation_play", "fluidsim.open_workspace"} <= operators
    assert "fluidsim.apply_changes" not in operators
    assert any(label["text"] == "Idle" for label in layout.labels)


def test_header_popover_hides_inactive_simulate_controls(monkeypatch):
    _env, layout, _scene, _domain = _draw_header_popover(monkeypatch, sample_type="PIC")
    assert set(layout.props) == {
        "quality",
        "sample_type",
        "viscosity_enabled",
        "surface_tension_enabled",
        "use_scene_gravity",
    }


def test_header_popover_without_a_domain_offers_guided_setup_only(monkeypatch):
    _env, layout, _scene, _domain = _draw_header_popover(monkeypatch, with_domain=False)
    assert not layout.props
    ids = [op["id"] for op in layout.operators]
    assert ids.count("fluidsim.setup_scene") == 2
    assert not {"screen.animation_play", "fluidsim.apply_changes"} & set(ids)
    assert any("domain" in label["text"].lower() for label in layout.labels)


def test_header_popover_follows_the_activity_and_the_runtime(monkeypatch):
    _env, layout, *_ = _draw_header_popover(monkeypatch, runtime_ready=False)
    assert any("no CUDA" in label["text"] for label in layout.labels)
    assert _operator(layout, "screen.animation_play")["enabled"] is True

    _env, layout, *_ = _draw_header_popover(
        monkeypatch, state_id="PRODUCTION_BAKE", owns_scene=True
    )
    assert _operator(layout, "fluidsim.bake_cancel")["text"] == "Cancel Production Bake"
    assert "screen.animation_play" not in {op["id"] for op in layout.operators}

    _env, layout, *_ = _draw_header_popover(monkeypatch, owns_scene=True)
    assert _operator(layout, "screen.animation_play")["text"] == "Play"
    assert "fluidsim.restart_simulation" in {op["id"] for op in layout.operators}


@pytest.mark.parametrize("runtime_ready", [True, False])
def test_header_popover_dims_simulate_controls_under_the_runtime_error(
    monkeypatch, runtime_ready
):
    """Without CUDA the toggles must not look like they will run: the reason
    sits directly above them and they are dimmed, yet still editable."""
    env = _header_env(monkeypatch)
    seen = {}

    def _transport(layout, *_args):
        seen["error_before_transport"] = any(
            "no CUDA" in label["text"] for label in layout.labels)

    def _quality(layout, _scene):
        seen["quality_layout"] = layout

    def _simulate(layout, _scene, _domain):
        seen["simulate_layout"] = layout
        seen["last_label"] = layout.labels[-1]["text"] if layout.labels else ""

    ui_header = env.ui_header
    monkeypatch.setattr(ui_header, "activity_ui_state", lambda _scene: {
        "id": "IDLE", "label": "Idle", "icon": "INFO", "owns_scene": False})
    monkeypatch.setattr(ui_header, "runtime_ui_state", lambda: (
        runtime_ready, "CUDA ready" if runtime_ready else "no CUDA"))
    monkeypatch.setattr(ui_header, "draw_pending_apply", lambda *_args: None)
    monkeypatch.setattr(ui_header, "draw_transport", _transport)
    monkeypatch.setattr(ui_header, "draw_quality", _quality)
    monkeypatch.setattr(ui_header, "draw_simulate_controls", _simulate)
    context, *_ = _stage_context()
    context.workspace = SimpleNamespace(name="Layout")
    panel = ui_header.FLUIDSIM_PT_header_popover()
    panel.layout = _Layout()
    panel.draw(context)

    settings = seen["simulate_layout"]
    assert seen["quality_layout"] is settings
    assert getattr(settings, "active", True) is runtime_ready
    assert settings.enabled is True
    assert seen["error_before_transport"] is False
    if not runtime_ready:
        assert "no CUDA" in seen["last_label"]


def test_header_popover_offers_apply_changes_only_when_something_is_pending(monkeypatch):
    _env, layout, *_ = _draw_header_popover(monkeypatch, pending_action="REINIT")
    assert "fluidsim.apply_changes" in {op["id"] for op in layout.operators}
    assert any(label["text"] == "Edits pending" for label in layout.labels)

    _env, layout, *_ = _draw_header_popover(monkeypatch, pending_action="NONE")
    assert "fluidsim.apply_changes" not in {op["id"] for op in layout.operators}


def test_header_popover_hides_the_workspace_button_inside_the_workspace(monkeypatch):
    _env, layout, *_ = _draw_header_popover(monkeypatch)
    button = _operator(layout, "fluidsim.open_workspace")
    assert button["text"] == "FluidSim Workspace"

    _env, layout, *_ = _draw_header_popover(monkeypatch, workspace_name="FluidSim")
    assert "fluidsim.open_workspace" not in {op["id"] for op in layout.operators}
    assert "screen.animation_play" in {op["id"] for op in layout.operators}


def _run_open_workspace(env):
    reports = []
    operator = env.ui_header.FLUIDSIM_OT_open_workspace()
    operator.report = lambda levels, message: reports.append((set(levels), message))
    result = operator.execute(SimpleNamespace(window=env.window))
    return result, reports


def test_open_workspace_creates_a_prepared_copy_of_the_layout_once(monkeypatch):
    env = _header_env(
        monkeypatch,
        area_specs=(("VIEW_3D", 1500, 900), ("OUTLINER", 300, 200), ("PROPERTIES", 300, 600)),
    )
    result, reports = _run_open_workspace(env)
    assert result == {"FINISHED"}
    assert env.calls == ["duplicate"]
    assert [w.name for w in env.workspaces] == ["Layout", "FluidSim"]
    created = env.workspaces.get("FluidSim")
    assert env.window.workspace is created
    assert created.object_mode == "OBJECT"
    areas = created.screens[0].areas
    assert [a.type for a in areas] == ["VIEW_3D", "DOPESHEET_EDITOR", "PROPERTIES"]
    assert areas[0].spaces[0].show_region_ui is True
    assert areas[1].ui_type == "TIMELINE"
    assert env.layout.object_mode == "SCULPT", "the user's own workspace is untouched"
    assert reports and "INFO" in next(iter(reports[0][0]))

    # The second press only switches back; it never duplicates again.
    env.window.workspace = env.layout
    result, _reports = _run_open_workspace(env)
    assert result == {"FINISHED"}
    assert env.calls == ["duplicate"]
    assert env.window.workspace is created
    assert len(env.workspaces) == 2


@pytest.mark.parametrize("duplicate", ["cancel", "silent"])
def test_open_workspace_reports_instead_of_switching_when_duplicate_fails(
    monkeypatch, duplicate
):
    env = _header_env(monkeypatch, duplicate=duplicate)
    result, reports = _run_open_workspace(env)
    assert result == {"CANCELLED"}
    assert env.window.workspace is env.layout
    assert [w.name for w in env.workspaces] == ["Layout"]
    assert reports and "WARNING" in next(iter(reports[0][0]))


def test_open_workspace_needs_a_window(monkeypatch):
    env = _header_env(monkeypatch)
    operator = env.ui_header.FLUIDSIM_OT_open_workspace
    assert operator.poll(SimpleNamespace(window=object()))
    assert not operator.poll(SimpleNamespace(window=None))
    assert not operator.poll(SimpleNamespace())


def test_prepare_workspace_makes_a_viewport_with_sidebar_and_a_timeline(monkeypatch):
    env = _header_env(monkeypatch)
    workspace = _fake_workspace(
        "W", (("OUTLINER", 800, 600), ("PROPERTIES", 300, 600), ("FILE_BROWSER", 800, 100))
    )
    env.ui_header.prepare_workspace(workspace)
    areas = workspace.screens[0].areas
    assert workspace.object_mode == "OBJECT"
    assert [a.type for a in areas] == ["VIEW_3D", "PROPERTIES", "DOPESHEET_EDITOR"]
    assert areas[0].spaces[0].show_region_ui is True
    assert areas[2].ui_type == "TIMELINE"
    assert areas[1].type_changes == [], "Properties is never repurposed"


def test_prepare_workspace_leaves_a_ready_layout_alone_but_opens_the_sidebar(
    monkeypatch,
):
    env = _header_env(monkeypatch)
    workspace = _fake_workspace(
        "W",
        (("VIEW_3D", 1000, 800), ("DOPESHEET_EDITOR", 1000, 80), ("OUTLINER", 200, 400)),
    )
    workspace.screens[0].areas[1].ui_type = "TIMELINE"
    env.ui_header.prepare_workspace(workspace)
    areas = workspace.screens[0].areas
    assert all(a.type_changes == [] for a in areas)
    assert areas[0].spaces[0].show_region_ui is True


def test_prepare_workspace_converts_only_the_smallest_spare_area_to_a_timeline(
    monkeypatch,
):
    env = _header_env(monkeypatch)
    workspace = _fake_workspace(
        "W",
        (
            ("VIEW_3D", 1000, 800),
            ("OUTLINER", 200, 400),
            ("FILE_BROWSER", 600, 60),
            ("PROPERTIES", 300, 400),
        ),
    )
    env.ui_header.prepare_workspace(workspace)
    areas = workspace.screens[0].areas
    assert [a.type for a in areas] == [
        "VIEW_3D",
        "OUTLINER",
        "DOPESHEET_EDITOR",
        "PROPERTIES",
    ]


def test_prepare_workspace_without_a_spare_area_adds_no_timeline(monkeypatch):
    env = _header_env(monkeypatch)
    workspace = _fake_workspace("W", (("VIEW_3D", 1000, 800), ("PROPERTIES", 300, 400)))
    env.ui_header.prepare_workspace(workspace)
    assert [a.type for a in workspace.screens[0].areas] == ["VIEW_3D", "PROPERTIES"]
    # A workspace object that lists no screens is tolerated too.
    env.ui_header.prepare_workspace(SimpleNamespace(object_mode="EDIT"))


def test_quality_scaled_settings_show_the_effective_value(monkeypatch):
    """Draft/Final rescale a few knobs as they reach the solver; the field keeps
    the authored value, so the value the solver runs is drawn beside it
    (Max Substeps 4 at Final runs 8 -- the HUD's count must not look wrong)."""
    _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")
    data = SimpleNamespace(
        max_substeps=4, pressure_iterations=40, voxel_size=0.02,
        particles_per_voxel=8, resolution_divisions=64, cfl=1.0,
    )

    def labels(quality):
        sys.modules["bpy"].context = SimpleNamespace(
            scene=SimpleNamespace(fluidsim=SimpleNamespace(quality=quality))
        )
        layout = _Layout()
        for name in ("max_substeps", "pressure_iterations", "voxel_size",
                     "particles_per_voxel", "resolution_divisions", "cfl"):
            assert ui_common.draw_property(layout, data, name)
        return [item["text"] for item in layout.labels], layout.props

    texts, props = labels("FINAL")
    assert "\u2192 8 (Final)" in texts          # max_substeps 4 -> 8
    assert "\u2192 80 (Final)" in texts         # pressure_iterations
    assert "\u2192 0.01 m (Final)" in texts     # voxel_size halves
    assert "\u2192 16 (Final)" in texts         # particles_per_voxel
    assert "\u2192 128 (Final)" in texts        # resolution_divisions
    assert len(texts) == 5                      # cfl is not scaled: no note
    assert len(props) == 6                      # every field is still editable

    texts, _ = labels("DRAFT")
    assert "\u2192 2 (Draft)" in texts
    assert "\u2192 0.04 m (Draft)" in texts

    texts, props = labels("PREVIEW")
    assert texts == []                          # x1: nothing to explain
    assert len(props) == 6

@pytest.mark.parametrize("divisions,voxel,tier", [
    (8, 0.125, "DRAFT"), (17, 1.0 / 17, "DRAFT"),
    (64, 0.0001, "FINAL"), (64, 0.02, "FINAL"),
])
def test_resolution_quality_note_matches_solver_grid(monkeypatch, divisions, voxel, tier):
    _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")
    from fluidSim_warp_blender51.sim.quality_contract import (
        AuthoredQualitySettings,
        quality_tier_fidelity,
        resolve_quality,
        scale_quality_value,
    )
    sys.modules["bpy"].context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(quality=tier)))
    data = SimpleNamespace(resolution_divisions=divisions, voxel_size=voxel)
    size = divisions * voxel
    effective_voxel = scale_quality_value("voxel_size", voxel, quality_tier_fidelity(tier))
    resolved = resolve_quality(AuthoredQualitySettings(voxel_size=effective_voxel),
                               ((0, 0, 0), (size, size / 2, size / 2)))
    actual = max(resolved.unpadded_voxel_dimensions)
    note = ui_common.quality_effective_note(data, "resolution_divisions")
    assert note == (f"\u2192 {actual} ({tier.title()})" if actual != divisions else "")
    assert data.resolution_divisions == divisions
    assert data.voxel_size == voxel


def test_quality_note_does_not_share_horizontal_space_with_editable_value(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_common = _reload_module("fluidSim_warp_blender51.blender.ui_common")
    sys.modules["bpy"].context = SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(quality="FINAL")))

    class Layout:
        def __init__(self, direction="COLUMN"):
            self.direction = direction
            self.items = []

        def column(self, **kwargs):
            child = Layout("COLUMN")
            self.items.append(child)
            return child

        def row(self, **kwargs):
            child = Layout("ROW")
            self.items.append(child)
            return child

        def prop(self, *args, **kwargs):
            self.items.append("PROP")

        def label(self, **kwargs):
            self.items.append("LABEL")

    def leaves(item):
        if isinstance(item, str):
            return {item}
        result = set()
        for child in item.items:
            result.update(leaves(child))
        return result

    def check_flow(item):
        if isinstance(item, str):
            return
        assert item.direction != "ROW" or not {"PROP", "LABEL"} <= leaves(item)
        for child in item.items:
            check_flow(child)

    layout = Layout()
    assert ui_common.draw_property(layout, SimpleNamespace(max_substeps=4), "max_substeps")
    assert leaves(layout) == {"PROP", "LABEL"}
    check_flow(layout)


def test_domain_physics_button_opens_the_scene_tab_not_physics_again(monkeypatch):
    """On the domain, "Open Scene FluidSim Settings" must leave the Physics tab."""
    _install_bpy_stub(monkeypatch)
    ui_physics = _reload_module("fluidSim_warp_blender51.blender.ui_physics")
    panels = _reload_module("fluidSim_warp_blender51.panels")

    class _RecordingLayout(_Layout):
        def operator(self, operator_id, **kwargs):
            super().operator(operator_id, **kwargs)
            props = SimpleNamespace()
            self._root.operators[-1]["props"] = props
            return props

    monkeypatch.setattr(ui_physics, "physics_object_kind", lambda _context: "DOMAIN")
    monkeypatch.setattr(ui_physics.file_compat, "draw_pre_bridge_warning", lambda *_a: None)
    domain = SimpleNamespace(name="FluidSim Domain")
    scene = SimpleNamespace(fluidsim=SimpleNamespace(domain_object=domain))
    panel = ui_physics.FLUIDSIM_PT_physics_root()
    panel.layout = _RecordingLayout()
    panel.draw(SimpleNamespace(scene=scene, object=domain, active_object=domain))
    button = _operator(panel.layout, "fluidsim.open_scene_properties")
    assert button["text"] == "Open Scene FluidSim Settings"
    assert button["props"].target == "SCENE"

    area = SimpleNamespace(type="PROPERTIES", spaces=SimpleNamespace(
        active=SimpleNamespace(context="PHYSICS")))
    context = SimpleNamespace(scene=scene, active_object=domain,
                              screen=SimpleNamespace(areas=[area]))
    reports = []
    op = SimpleNamespace(target="SCENE", report=lambda level, text: reports.append(text))
    assert panels.FLUIDSIM_OT_open_scene_properties.execute(op, context) == {"FINISHED"}
    assert area.spaces.active.context == "SCENE"
    assert reports == ["FluidSim controls are in Scene Properties"]
