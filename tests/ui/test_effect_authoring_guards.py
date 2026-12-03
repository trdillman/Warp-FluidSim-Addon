"""Execute authoring adapters with the existing RNA/UI boundary doubles."""
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest
from test_operator_panel_behavior import (
    _effect_authoring_context,
    _install_bpy_stub,
    _Layout,
    _reload_module,
)


@pytest.fixture
def workspace(monkeypatch):
    _install_bpy_stub(monkeypatch)
    return _reload_module("fluidSim_warp_blender51.blender.effect_workspace")


AUTHORING_ACTIONS = [
    "effect_create_custom", "effect_convert_to_custom", "effect_parameter_add",
    "effect_parameter_remove", "effect_parameter_move", "effect_kernel_add",
    "effect_kernel_remove", "effect_field_add", "effect_field_remove",
    "effect_generate_boilerplate", "effect_session_trust", "effect_test_sandbox", "effect_validate_kernel",
    "effect_install_to_library", "open_effect_authoring_workspace",
]


@pytest.mark.parametrize("name", AUTHORING_ACTIONS)
def test_authoring_actions_require_opt_in_even_on_direct_execute(workspace, name):
    cls = getattr(workspace, "FLUIDSIM_OT_" + name)
    off = _effect_authoring_context(authoring=False, item=SimpleNamespace())
    on = _effect_authoring_context(authoring=True, item=SimpleNamespace())
    assert hasattr(cls, "poll") and not cls.poll(off)
    assert cls.poll(on)
    # Cancellation must precede accessing authoring state or creating side effects.
    assert cls().execute(off) == {"CANCELLED"}


@pytest.mark.parametrize("kind", ["FLOAT", "INT"])
@pytest.mark.parametrize("enabled", [False, True])
def test_numeric_bounds_can_be_enabled_and_disabled(workspace, kind, enabled):
    param = SimpleNamespace(key="unused", kind=kind, has_minimum=enabled, has_maximum=enabled)
    item = SimpleNamespace(parameters=[param], kernels=[], effect_id="custom.test",
                           trust_state="LOCAL_TRUSTED", safe_mode=True, instance_id="test",
                           calls=0, elements=0, submission_ms=0, runtime_error="",
                           compile_report_json="{}", definition_json="")
    panel = workspace.FLUIDSIM_PT_effect_warp_code()
    panel.layout = _Layout()
    context = _effect_authoring_context(authoring=True, item=item)
    stack = context.scene.fluidsim_effects
    stack.last_warp_version = ""
    stack.last_compile_seconds = stack.last_sandbox_seconds = 0
    panel.draw(context)
    assert panel.layout.drawn_enabled("has_minimum") is True
    assert panel.layout.drawn_enabled("has_maximum") is True
    assert panel.layout.drawn_enabled("minimum") is enabled
    assert panel.layout.drawn_enabled("maximum") is enabled


def _parameter(workspace, *, binding="strength", source="pass"):
    effects = workspace.effects
    # Keep the real RNA callbacks while substituting only bpy's storage boundary.
    declaration = eval(effects.FLUIDSIM_PG_effect_parameter.__annotations__["key"],
                       dict(vars(effects), StringProperty=lambda **kw: kw))

    class Parameter(dict):
        @property
        def key(self):
            return self.get("key", "")

        @key.setter
        def key(self, value):
            if "set" in declaration:
                declaration["set"](self, value)
            else:
                self["key"] = value

    param = Parameter(key="strength")
    kernel = SimpleNamespace(kernel_id="main", parameter_keys_csv=binding,
                             parameter_keys_authored=True,
                             source_text=SimpleNamespace(as_string=lambda: source))
    item = SimpleNamespace(parameters=[param], kernels=[kernel], definition_json="")
    param.id_data = SimpleNamespace(fluidsim_effects=SimpleNamespace(items=[item]))
    return param, kernel


@pytest.mark.parametrize("binding,source", [("strength", "pass"), ("", "x = strength")])
def test_referenced_parameter_rename_is_rejected_without_changing_sources(workspace, binding, source):
    param, kernel = _parameter(workspace, binding=binding, source=source)
    with pytest.raises(ValueError, match="[Uu]nbind|[Rr]emove"):
        param.key = "new_strength"
    assert param.key == "strength"
    assert kernel.parameter_keys_csv == binding
    assert kernel.source_text.as_string() == source


def test_unreferenced_parameter_rename_and_unchanged_assignment_work(workspace):
    param, _ = _parameter(workspace, binding="", source="pass")
    param.key = "unused"
    assert param.key == "unused"
    bound, _ = _parameter(workspace)
    bound.key = "strength"
    assert bound.key == "strength"


@pytest.mark.parametrize("source_only", [False, True])
def test_legacy_definition_references_also_prevent_rename(workspace, source_only):
    from fluidSim_warp_blender51.sim.effects.templates import particle_force_template

    param, kernel = _parameter(workspace, binding="", source="pass")
    original = particle_force_template()
    original = replace(original, kernels=(replace(original.kernels[0],
                       kernel_id="main", parameter_keys=() if source_only else ("strength",)),))
    item = param.id_data.fluidsim_effects.items[0]
    item.definition_json = json.dumps(original.to_dict())
    kernel.parameter_keys_authored = False
    kernel.source_text = None
    with pytest.raises(ValueError, match="Unbind"):
        param.key = "new_strength"
    assert param.key == "strength"


def test_rename_checks_all_kernels_not_only_first(workspace):
    param, kernel = _parameter(workspace)
    item = param.id_data.fluidsim_effects.items[0]
    item.kernels.insert(0, SimpleNamespace(kernel_id="unrelated", parameter_keys_csv="",
                                         parameter_keys_authored=True, source_text=None))
    with pytest.raises(ValueError, match="Unbind"):
        param.key = "new_strength"
    assert kernel.parameter_keys_csv == "strength"


def test_initial_key_assignment_needs_no_owner(workspace):
    param, _ = _parameter(workspace, binding="", source="pass")
    param["key"] = ""
    param.id_data = None
    param.key = "initial"
    assert param.key == "initial"
