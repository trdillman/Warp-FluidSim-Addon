"""Every icon name the add-on draws must exist in Blender 5.2.

Blender raises on an unknown icon name and stops drawing the panel at that
line, so one typo hides every control after it. That is how the Demo Gallery
showed only its first demo: the second tile asked for ``"WATER"``, which is not
a Blender icon. ``blender_5_2_icons.txt`` is the icon enum dumped from Blender
5.2.5 (``UILayout.prop``'s ``icon`` parameter); refresh it when the supported
Blender changes.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADDON = ROOT / "fluidSim_warp_blender51"
ICONS = frozenset((Path(__file__).with_name("blender_5_2_icons.txt"))
                  .read_text(encoding="utf-8").split())

# Calls whose ``icon=`` keyword is a Blender icon name.
_SKIP_PARTS = {"tests", "resources", "__pycache__"}


def _sources():
    for path in sorted(ADDON.rglob("*.py")):
        if _SKIP_PARTS.isdisjoint(path.relative_to(ADDON).parts):
            yield path


def _icon_literals(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == "icon":
            for value in _string_values(node.value):
                yield node.value.lineno, value
        # {"icon": "NAME"} catalog entries (Demo Gallery, palette, menus).
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if isinstance(key, ast.Constant) and key.value == "icon":
                    for text in _string_values(value):
                        yield value.lineno, text
        # (identifier, name, description, ICON, number) enum items.
        if (isinstance(node, ast.Tuple) and len(node.elts) == 5
                and all(isinstance(e, ast.Constant) for e in node.elts)
                and isinstance(node.elts[3].value, str)
                and isinstance(node.elts[4].value, int)
                and node.elts[3].value.isupper()):
            yield node.lineno, node.elts[3].value


def _string_values(node):
    """String constants a value can evaluate to (plain, or either side of ``a if c else b``)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        yield node.value
    elif isinstance(node, ast.IfExp):
        yield from _string_values(node.body)
        yield from _string_values(node.orelse)
    elif isinstance(node, ast.Dict):
        for value in node.values:
            yield from _string_values(value)


def test_the_pinned_icon_list_is_a_real_blender_dump():
    assert len(ICONS) > 900
    assert {"NONE", "ERROR", "MOD_FLUIDSIM", "MATFLUID", "IMGDISPLAY"} <= ICONS


def test_every_icon_name_in_the_add_on_exists_in_blender():
    unknown = []
    checked = 0
    for path in _sources():
        for line, name in _icon_literals(path):
            if not name or name.startswith(("{", "%")):
                continue
            checked += 1
            if name not in ICONS:
                unknown.append(f"{path.relative_to(ROOT)}:{line}: {name}")
    assert checked > 100
    assert unknown == []
