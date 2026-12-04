"""The reusable Warp runtime: found from any worktree, selectable, and never downloads."""

import json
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


def test_a_pointer_file_names_a_runtime_elsewhere(tmp_path):
    shared = tmp_path / "shared" / ".runtime"
    clone = tmp_path / "clone"
    clone.mkdir()
    (clone / rt.POINTER_NAME).write_text(f"{shared}\n", encoding="utf-8")
    assert rt.runtime_root({}, clone) == shared.resolve()
    assert rt.runtime_root({rt.DIR_ENV: str(tmp_path / "env")}, clone) == (tmp_path / "env").resolve()
