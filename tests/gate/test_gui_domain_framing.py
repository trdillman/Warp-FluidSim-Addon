import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock


def test_foreign_view_layer_skips_framing_before_state_access():
    source = Path(__file__).parents[1] / "acceptance/blender_gui_acceptance.py"
    tree = ast.parse(source.read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                and n.name == "_frame_domain_in_view")
    domain = SimpleNamespace(name="Domain")
    bpy = SimpleNamespace(context=SimpleNamespace(
        scene=SimpleNamespace(fluidsim=SimpleNamespace(domain_object=domain))))
    namespace = {"bpy": bpy}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), namespace)
    # Missing preference/active APIs deliberately fail if the guard is too late.
    namespace["_frame_domain_in_view"]({"window": SimpleNamespace(
        view_layer=SimpleNamespace(objects={}))})
    namespace["_frame_domain_in_view"](None)
