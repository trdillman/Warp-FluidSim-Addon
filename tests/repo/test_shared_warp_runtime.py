"""The reusable Warp runtime: found from any worktree, selectable, and never downloads."""

import json
import os
import sys
import types
from pathlib import Path

import pytest

from tools.runtime import warp_runtime as rt


def make_runtime(root: Path) -> None:
    versions = {}
    for short in rt.VERSIONS:
        (root / f"warp-{short}" / "warp").mkdir(parents=True)
        (root / f"warp-{short}" / "warp" / "__init__.py").write_text("")
        versions[short] = {"version": f"{short}.0"}
    (root / "manifest.json").write_text(json.dumps({"versions": versions}))


def test_default_is_1_20_and_the_variable_selects_the_legacy_copy(tmp_path):
    make_runtime(tmp_path)
    env = {rt.DIR_ENV: str(tmp_path)}
    assert rt.resolve(environ=env).full_version == "1.20.0"
    assert rt.resolve(environ={**env, rt.VERSION_ENV: "1.19"}).full_version == "1.19.0"
    assert rt.resolve("1.19.0", environ=env).site == tmp_path.resolve() / "warp-1.19"
    with pytest.raises(rt.WarpRuntimeError, match="unknown Warp runtime"):
        rt.resolve("1.18", environ=env)


def test_a_missing_version_is_one_line_with_the_build_command(tmp_path):
    with pytest.raises(rt.WarpRuntimeError) as info:
        rt.resolve(environ={rt.DIR_ENV: str(tmp_path)})
    assert "\n" not in str(info.value) and "setup_warp_runtime.py" in str(info.value)


def test_a_linked_worktree_shares_the_main_checkout_runtime(tmp_path):
    # `André` is not ASCII: main_checkout() reads this file as UTF-8, so a
    # locale encoding such as cp1252 would raise UnicodeDecodeError.
    git_dir = tmp_path / "André" / "main" / ".git" / "worktrees" / "side"
    git_dir.mkdir(parents=True)
    (git_dir / "commondir").write_text("../..\n", encoding="utf-8")
    side = tmp_path / "side"
    side.mkdir()
    (side / ".git").write_text(f"gitdir: {git_dir.as_posix()}\n", encoding="utf-8")
    assert rt.runtime_root({}, side) == (tmp_path / "André" / "main").resolve() / ".runtime"


def test_a_machine_without_a_runtime_keeps_its_own_warp(tmp_path, monkeypatch):
    monkeypatch.delenv(rt.DIR_ENV, raising=False)
    monkeypatch.delenv(rt.VERSION_ENV, raising=False)
    monkeypatch.setattr(rt, "runtime_root", lambda *a: tmp_path / "absent")
    monkeypatch.setattr(rt, "pointer_target", lambda *a: None)
    assert rt.activate_in_process() is None


def _another_add_ons_warp(monkeypatch, tmp_path, version):
    """Pretend a Blender add-on already imported Warp from its own folder."""
    package = tmp_path / "extensions_local" / "site-packages" / "warp"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("")
    module = types.ModuleType("warp")
    module.__file__ = str(package / "__init__.py")
    module.__version__ = version
    monkeypatch.setitem(sys.modules, "warp", module)
    return package.parent


def _ask_for_the_legacy_runtime(monkeypatch, tmp_path):
    root = tmp_path / "runtime"
    root.mkdir()
    make_runtime(root)
    monkeypatch.setenv(rt.DIR_ENV, str(root))
    monkeypatch.setenv(rt.VERSION_ENV, "1.19")
    monkeypatch.delenv("WARP_CACHE_PATH", raising=False)


def test_the_same_warp_already_imported_by_another_add_on_is_kept(tmp_path, monkeypatch):
    # Blender 5.2 with Tyler's own add-ons: one of them imports Warp 1.19.0 from the
    # shared extensions folder before FluidSim's loader runs.
    _ask_for_the_legacy_runtime(monkeypatch, tmp_path)
    site = _another_add_ons_warp(monkeypatch, tmp_path, "1.19.0")
    path_before = list(sys.path)

    runtime = rt.activate_in_process()

    assert runtime is not None and runtime.full_version == "1.19.0"
    assert runtime.shared_from == site.resolve()
    assert sys.path == path_before  # nothing put in front of the copy in use
    assert "WARP_CACHE_PATH" not in os.environ


def test_a_different_warp_already_imported_is_one_line_naming_both_versions(tmp_path, monkeypatch):
    _ask_for_the_legacy_runtime(monkeypatch, tmp_path)
    _another_add_ons_warp(monkeypatch, tmp_path, "1.18.0")

    with pytest.raises(rt.WarpRuntimeError) as info:
        rt.activate_in_process()

    message = str(info.value)
    assert "\n" not in message
    assert "1.18.0" in message and "1.19.0" in message
    assert "--factory-startup" in message


def test_a_warp_of_unknown_version_already_imported_is_refused(tmp_path, monkeypatch):
    _ask_for_the_legacy_runtime(monkeypatch, tmp_path)
    _another_add_ons_warp(monkeypatch, tmp_path, "")

    with pytest.raises(rt.WarpRuntimeError, match="unknown version"):
        rt.activate_in_process()


def test_a_pointer_file_names_a_runtime_elsewhere(tmp_path):
    shared = tmp_path / "shared" / ".runtime"
    clone = tmp_path / "clone"
    clone.mkdir()
    (clone / rt.POINTER_NAME).write_text(f"{shared}\n", encoding="utf-8")
    assert rt.runtime_root({}, clone) == shared.resolve()
    assert rt.runtime_root({rt.DIR_ENV: str(tmp_path / "env")}, clone) == (tmp_path / "env").resolve()
