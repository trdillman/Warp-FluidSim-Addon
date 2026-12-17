"""Tests for the Warp installer module."""

from __future__ import annotations

import errno
import hashlib
import io
import json
import pathlib
import sys
import types
import zipfile
from types import SimpleNamespace
from unittest import mock

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_RELEASE = ROOT.parent / "tools" / "release"

# Ensure the addon package is importable
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))


def test_wheel_lock_exists_and_has_valid_structure():
    """Verify the wheel lock file exists and has the expected structure."""
    lock_path = TOOLS_RELEASE / "wheels.lock.json"
    assert lock_path.is_file(), f"Wheel lock file not found: {lock_path}"

    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    assert "warp_version" in lock
    assert "distribution_version" in lock
    assert "files" in lock
    assert isinstance(lock["files"], dict)
    assert len(lock["files"]) >= 1

    for _filename, meta in lock["files"].items():
        assert "sha256" in meta
        assert "size" in meta
        assert "url" in meta
        assert "platform" in meta
        assert len(meta["sha256"]) == 64
        assert isinstance(meta["size"], int)
        assert meta["size"] > 0
        assert meta["url"].startswith("https://")


@pytest.mark.skipif(sys.platform != "win32", reason="Windows filesystem path limit")
def test_extract_and_clear_owned_warp_with_long_paths(tmp_path):
    from fluidSim_warp_blender51 import warp_installer

    destination = tmp_path / ("extension-profile-" * 7) / ".local"
    member = "warp_lang-1.19.0.dist-info/licenses/licenses/reproducible_floating_sums-LICENSE.txt"
    assert len(str(destination / member)) > 260
    wheel = tmp_path / "test.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("warp/__init__.py", "__version__ = '1.19.0'\n")
        archive.writestr(member, "license evidence")
    warp_installer._extract_wheel(wheel, destination)
    extended = pathlib.Path("\\\\?\\" + str(destination.resolve()))
    assert (extended / member).read_text() == "license evidence"
    unrelated = destination / "keep.txt"
    unrelated.write_text("preserve")
    warp_installer._clear_owned_warp(destination)
    assert not (extended / "warp").exists()
    assert not (extended / "warp_lang-1.19.0.dist-info").exists()
    assert unrelated.read_text() == "preserve"


def test_get_wheel_info_returns_info_for_supported_platforms():
    """Verify that get_wheel_info_for_platform returns info for known platforms."""
    from fluidSim_warp_blender51.warp_installer import get_wheel_info_for_platform

    for platform in ("windows-x64", "linux-x64"):
        info = get_wheel_info_for_platform(platform)
        assert info is not None, f"No wheel info for platform: {platform}"
        assert info.platform == platform
        assert info.filename.endswith(".whl")
        assert len(info.sha256) == 64
        assert info.size > 0
        assert info.url.startswith("https://")


def test_get_wheel_info_returns_none_for_unsupported_platform():
    """Verify that get_wheel_info_for_platform returns None for unsupported platforms."""
    from fluidSim_warp_blender51.warp_installer import get_wheel_info_for_platform

    assert get_wheel_info_for_platform("macos-arm64") is None
    assert get_wheel_info_for_platform("linux-arm64") is None


def test_install_result_dataclass():
    """Verify InstallResult dataclass works correctly."""
    from fluidSim_warp_blender51.warp_installer import InstallResult

    result = InstallResult(success=True, message="OK", version="1.19.0")
    assert result.success is True
    assert result.message == "OK"
    assert result.version == "1.19.0"
    assert result.already_installed is False

    result2 = InstallResult(
        success=True, message="Already installed", version="1.19.0", already_installed=True
    )
    assert result2.already_installed is True


def _seed_owned_warp(site: pathlib.Path, version: str) -> None:
    package = site / "warp"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(f'__version__ = "{version}"\n', encoding="utf-8")
    (site / f"warp_lang-{version}.dist-info").mkdir()


def _isolate_install(monkeypatch, owned: pathlib.Path, *, importable: pathlib.Path | None = None):
    from fluidSim_warp_blender51 import warp_installer

    monkeypatch.setattr(warp_installer, "_user_site_warp_path", lambda: None)
    monkeypatch.setattr(warp_installer, "_importable_warp_file", lambda: importable)
    monkeypatch.setattr(
        warp_installer, "_default_install_target", lambda create=False: owned
    )


def _snapshot(root: pathlib.Path) -> dict[str, bytes]:
    if not root.exists():
        return {}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


def test_install_warp_returns_already_installed_when_certified(tmp_path, monkeypatch):
    """An owned 1.19.0 copy is success and does not download or write."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    before = _snapshot(tmp_path)
    _isolate_install(
        monkeypatch,
        tmp_path,
        importable=(tmp_path / "warp" / "__init__.py").resolve(),
    )
    download = mock.Mock()
    extract = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)
    monkeypatch.setattr(warp_installer, "_extract_wheel", extract)

    result = warp_installer.install_warp()

    assert result.success is True
    assert result.already_installed is True
    assert "already installed" in result.message.lower()
    download.assert_not_called()
    extract.assert_not_called()
    assert _snapshot(tmp_path) == before


def test_install_warp_repairs_a_corrupted_owned_certified_copy(tmp_path, monkeypatch):
    """A repair leaves loaded files untouched, then applies before the next import."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    (tmp_path / "warp" / "__init__.py").write_text(
        'raise RuntimeError("corrupted runtime")\n',
        encoding="utf-8",
    )
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        archive.writestr("warp/__init__.py", '__version__ = "1.19.0"\n')
        archive.writestr("warp_lang-1.19.0.dist-info/METADATA", "Name: warp-lang\n")
    wheel_bytes = payload.getvalue()
    info = mock.Mock(
        filename="warp_lang-1.19.0-py3-none-manylinux_2_28_x86_64.whl",
        sha256=hashlib.sha256(wheel_bytes).hexdigest(),
        size=len(wheel_bytes),
        url="https://files.pythonhosted.org/packages/locked/warp.whl",
        platform="linux-x64",
    )

    def fake_download(url, destination, **_kwargs):
        assert url == info.url
        destination.write_bytes(wheel_bytes)

    _isolate_install(
        monkeypatch,
        tmp_path,
        importable=(tmp_path / "warp" / "__init__.py").resolve(),
    )
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "_download_wheel", fake_download)
    monkeypatch.setattr(warp_installer, "_online_access_block_reason", lambda: None)
    clear_owned = mock.Mock(wraps=warp_installer._clear_owned_warp)
    monkeypatch.setattr(warp_installer, "_clear_owned_warp", clear_owned)
    monkeypatch.setitem(
        sys.modules,
        "warp",
        SimpleNamespace(__file__=str(tmp_path / "warp" / "__init__.py")),
    )

    result = warp_installer.install_warp(force_reinstall=True)

    assert result.success is True
    assert result.already_installed is False
    assert result.version == "1.19.0"
    assert "Restart Blender" in result.message
    clear_owned.assert_not_called()
    assert "corrupted runtime" in (tmp_path / "warp" / "__init__.py").read_text(
        encoding="utf-8"
    )
    assert warp_installer._pending_repair_path(tmp_path).is_file()

    monkeypatch.delitem(sys.modules, "warp")
    with pytest.raises(RuntimeError, match="Restart Blender"):
        warp_installer.ensure_installed_warp_on_path()
    clear_owned.assert_not_called()

    warp_installer._pending_repair_pid_path(tmp_path).write_text("0", encoding="ascii")
    warp_installer.ensure_installed_warp_on_path()

    clear_owned.assert_called_once_with(tmp_path)
    assert not warp_installer._pending_repair_path(tmp_path).exists()
    assert (tmp_path / "warp" / "__init__.py").read_text(encoding="utf-8") == (
        '__version__ = "1.19.0"\n'
    )


@pytest.mark.parametrize("missing", ["dist-info", "init"])
def test_loaded_owned_warp_with_missing_metadata_is_staged(tmp_path, monkeypatch, missing):
    """Damaged version metadata must never allow writes over loaded native code."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    init = tmp_path / "warp" / "__init__.py"
    (tmp_path / "warp" / "native.dll").write_bytes(b"loaded-native-code")
    if missing == "dist-info":
        (tmp_path / "warp_lang-1.19.0.dist-info").rmdir()
    else:
        init.unlink()
    before = _snapshot(tmp_path)
    _isolate_install(monkeypatch, tmp_path, importable=init.resolve())
    monkeypatch.setitem(sys.modules, "warp", SimpleNamespace(__file__=str(init)))
    assert warp_installer._owned_distribution_version(tmp_path) is None
    payload = b"certified-locked-test-wheel"
    info = mock.Mock(
        filename="certified.whl", size=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
        url="https://files.pythonhosted.org/packages/locked/warp.whl",
    )
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(
        warp_installer, "_download_wheel",
        lambda _url, destination, **_kwargs: destination.write_bytes(payload),
    )
    monkeypatch.setattr(warp_installer, "_online_access_block_reason", lambda: None)
    extract = mock.Mock()
    clear = mock.Mock()
    monkeypatch.setattr(warp_installer, "_extract_wheel", extract)
    monkeypatch.setattr(warp_installer, "_clear_owned_warp", clear)

    result = warp_installer.install_warp(force_reinstall=True)

    assert result.success is True
    assert "Restart Blender" in result.message
    extract.assert_not_called()
    clear.assert_not_called()
    for relative, content in before.items():
        assert (tmp_path / relative).read_bytes() == content
    assert warp_installer._pending_repair_path(tmp_path).read_bytes() == payload


def test_pending_repair_rejects_tampering_before_deleting_owned_files(
    tmp_path,
    monkeypatch,
):
    """Fresh startup re-verifies a staged wheel before touching the old runtime."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    original = _snapshot(tmp_path)
    wheel = tmp_path / "source.whl"
    wheel.write_bytes(b"certified-wheel")
    info = mock.Mock(
        sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
        size=wheel.stat().st_size,
    )
    _isolate_install(monkeypatch, tmp_path)
    monkeypatch.delitem(sys.modules, "warp", raising=False)
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    warp_installer._stage_pending_repair(wheel, tmp_path, info)
    warp_installer._pending_repair_path(tmp_path).write_bytes(b"tampered")
    warp_installer._pending_repair_pid_path(tmp_path).write_text("0", encoding="ascii")
    clear_owned = mock.Mock(wraps=warp_installer._clear_owned_warp)
    monkeypatch.setattr(warp_installer, "_clear_owned_warp", clear_owned)

    with pytest.raises(RuntimeError, match="checksum or size"):
        warp_installer.ensure_installed_warp_on_path()

    clear_owned.assert_not_called()
    for relative, content in original.items():
        assert (tmp_path / relative).read_bytes() == content


@pytest.mark.parametrize("cross_volume", [False, True])
def test_pending_repair_extracts_outside_a_deep_owned_path(tmp_path, monkeypatch, cross_volume):
    """Fresh repair extraction does not amplify a deep Windows extension path."""
    from fluidSim_warp_blender51 import warp_installer

    owned = tmp_path / ("deep-extension-path-" * 5) / ("repository-name-" * 4) / ".local"
    _seed_owned_warp(owned, "1.19.0")
    wheel = tmp_path / "certified.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("warp/__init__.py", '__version__ = "1.19.0"\n')
        archive.writestr(
            "warp/examples/benchmarks/benchmark_tile_matmul_pipelined.py",
            "# installed\n",
        )
        archive.writestr("warp_lang-1.19.0.dist-info/METADATA", "Name: warp-lang\n")
        archive.writestr(
            "warp_lang-1.19.0.dist-info/licenses/licenses/reproducible_floating_sums-LICENSE.txt",
            "license evidence",
        )
    info = mock.Mock(
        sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
        size=wheel.stat().st_size,
    )
    _isolate_install(monkeypatch, owned)
    monkeypatch.delitem(sys.modules, "warp", raising=False)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    warp_installer._stage_pending_repair(wheel, owned, info)
    warp_installer._pending_repair_pid_path(owned).write_text("0", encoding="ascii")
    extract_wheel = warp_installer._extract_wheel
    extraction_targets = []

    def guarded_extract(source, destination):
        extraction_targets.append(destination)
        assert not destination.resolve().is_relative_to(owned.resolve())
        extract_wheel(source, destination)

    monkeypatch.setattr(warp_installer, "_extract_wheel", guarded_extract)
    if cross_volume:
        monkeypatch.setattr(
            warp_installer.shutil.os, "rename",
            mock.Mock(side_effect=OSError(errno.EXDEV, "cross-volume promotion")),
        )

    warp_installer.ensure_installed_warp_on_path()

    assert len(extraction_targets) == 1
    assert (owned / "warp" / "examples" / "benchmarks").is_dir()
    assert not warp_installer._pending_repair_path(owned).exists()
    license_path = (
        warp_installer._filesystem_path(owned)
        / "warp_lang-1.19.0.dist-info/licenses/licenses/reproducible_floating_sums-LICENSE.txt"
    )
    assert license_path.read_text() == "license evidence"
    warp_installer._clear_owned_warp(owned)
    assert not license_path.exists()


@pytest.mark.parametrize("member", ["../escape.txt", "/escape.txt"])
def test_wheel_extraction_rejects_escaping_members(tmp_path, member):
    from fluidSim_warp_blender51 import warp_installer

    unrelated = tmp_path / "escape.txt"
    unrelated.write_text("preserve")
    wheel = tmp_path / "unsafe.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr(member, "overwrite")
    with pytest.raises(RuntimeError, match="escapes the install directory"):
        warp_installer._extract_wheel(wheel, tmp_path / "owned")
    assert unrelated.read_text() == "preserve"


def test_pending_repair_keeps_old_wheel_if_pid_guard_cannot_be_committed(
    tmp_path,
    monkeypatch,
):
    """A marker-write failure cannot expose a new wheel under an old PID guard."""
    from fluidSim_warp_blender51 import warp_installer

    pending = warp_installer._pending_repair_path(tmp_path)
    pid_marker = warp_installer._pending_repair_pid_path(tmp_path)
    pending.write_bytes(b"previous-wheel")
    pid_marker.write_text("0", encoding="ascii")
    wheel = tmp_path / "source.whl"
    wheel.write_bytes(b"replacement-wheel")
    info = mock.Mock(
        sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
        size=wheel.stat().st_size,
    )
    replace = pathlib.Path.replace

    def fail_pid_guard(source, target):
        if source.name == f"{pid_marker.name}.part":
            raise OSError("simulated marker write failure")
        return replace(source, target)

    monkeypatch.setattr(pathlib.Path, "replace", fail_pid_guard)

    with pytest.raises(OSError, match="marker write failure"):
        warp_installer._stage_pending_repair(wheel, tmp_path, info)

    assert pending.read_bytes() == b"previous-wheel"
    assert pid_marker.read_text(encoding="ascii") == "0"


def test_install_warp_leaves_a_newer_untested_owned_warp_in_place(tmp_path, monkeypatch):
    """A newer 1.x copy in this extension's directory is not replaced."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    before = _snapshot(tmp_path)
    _isolate_install(monkeypatch, tmp_path)
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp()

    assert result.success is True
    assert result.already_installed is True
    download.assert_not_called()
    assert _snapshot(tmp_path) == before


@pytest.mark.parametrize("loaded", [False, True])
def test_install_warp_refuses_a_foreign_warp_without_writing(tmp_path, monkeypatch, loaded):
    """A discoverable or loaded foreign Warp is preserved."""
    from fluidSim_warp_blender51 import warp_installer

    foreign = tmp_path / "other_addon" / "warp" / "__init__.py"
    foreign.parent.mkdir(parents=True)
    foreign.write_text('__version__ = "1.16.0"\n', encoding="utf-8")
    owned = tmp_path / "owned"
    _isolate_install(monkeypatch, owned, importable=foreign.resolve())
    monkeypatch.delitem(sys.modules, "warp", raising=False)
    if loaded:
        monkeypatch.setitem(sys.modules, "warp", SimpleNamespace(__file__=str(foreign)))
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp()

    assert result.success is False
    state = "already loaded" if loaded else "available to import"
    assert f"Warp is {state} from" in result.message
    assert "does not own" in result.message
    assert "Use a separate Blender profile" in result.message
    assert str(foreign.resolve()) in result.message
    download.assert_not_called()
    assert not owned.exists()
    assert foreign.read_text(encoding="utf-8") == '__version__ = "1.16.0"\n'


def test_install_warp_refuses_user_site_packages_without_writing(tmp_path, monkeypatch):
    """An older Warp in Blender's user site-packages is not replaced."""
    from fluidSim_warp_blender51 import warp_installer

    user_init = tmp_path / "site-packages" / "warp" / "__init__.py"
    user_init.parent.mkdir(parents=True)
    user_init.write_text('__version__ = "1.16.0"\n', encoding="utf-8")
    owned = tmp_path / "owned"
    monkeypatch.setattr(warp_installer, "_user_site_warp_path", lambda: user_init.resolve())
    monkeypatch.setattr(warp_installer, "_default_install_target", lambda create=False: owned)
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp()

    assert result.success is False
    assert "user site-packages" in result.message
    download.assert_not_called()
    assert not owned.exists()
    assert user_init.read_text(encoding="utf-8") == '__version__ = "1.16.0"\n'


def test_install_warp_replaces_only_an_older_copy_in_the_owned_directory(tmp_path, monkeypatch):
    """An older Warp in this extension's directory is replaced from the locked URL."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.16.0")
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        archive.writestr("warp/__init__.py", '__version__ = "1.19.0"\n')
        archive.writestr("warp_lang-1.19.0.dist-info/METADATA", "Name: warp-lang\n")
    wheel_bytes = payload.getvalue()
    info = mock.Mock(
        filename="warp_lang-1.19.0-py3-none-manylinux_2_28_x86_64.whl",
        sha256=hashlib.sha256(wheel_bytes).hexdigest(),
        size=len(wheel_bytes),
        url="https://files.pythonhosted.org/packages/locked/warp.whl",
        platform="linux-x64",
    )

    def fake_download(url, destination, **_kwargs):
        assert url == info.url
        destination.write_bytes(wheel_bytes)

    _isolate_install(monkeypatch, tmp_path)
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "_download_wheel", fake_download)
    monkeypatch.setattr(warp_installer, "_sha256_path", lambda _path: info.sha256)
    monkeypatch.setattr(warp_installer, "_online_access_block_reason", lambda: None)

    result = warp_installer.install_warp()

    assert result.success is True
    assert result.already_installed is False
    assert result.version == "1.19.0"
    assert (tmp_path / "warp_lang-1.19.0.dist-info").is_dir()
    assert not (tmp_path / "warp_lang-1.16.0.dist-info").exists()


def test_install_warp_stops_when_online_access_is_off(tmp_path, monkeypatch):
    """bpy.app.online_access false blocks the download."""
    from fluidSim_warp_blender51 import warp_installer

    bpy = types.ModuleType("bpy")
    bpy.app = SimpleNamespace(online_access=False, online_access_override=False)
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    _isolate_install(monkeypatch, tmp_path)
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp()

    assert result.success is False
    assert "Enable online access in System preferences" in result.message
    download.assert_not_called()
    assert _snapshot(tmp_path) == {}


def test_install_warp_stops_when_blender_was_started_offline(tmp_path, monkeypatch):
    """--offline-mode is bpy.app.online_access_override, not a private setting."""
    from fluidSim_warp_blender51 import warp_installer

    bpy = types.ModuleType("bpy")
    bpy.app = SimpleNamespace(online_access=False, online_access_override=True)
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    _isolate_install(monkeypatch, tmp_path)
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp()

    assert result.success is False
    assert "Launch Blender without --offline-mode" in result.message
    download.assert_not_called()


def test_install_warp_reports_extract_failure_without_claiming_success(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer

    payload = b"certified-wheel"
    info = mock.Mock(
        filename="warp.whl",
        sha256=hashlib.sha256(payload).hexdigest(),
        size=len(payload),
        url="https://files.pythonhosted.org/packages/locked/warp.whl",
        platform="linux-x64",
    )

    def fake_download(_url, destination, **_kwargs):
        destination.write_bytes(payload)

    _isolate_install(monkeypatch, tmp_path)
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "_download_wheel", fake_download)
    monkeypatch.setattr(warp_installer, "_sha256_path", lambda _path: info.sha256)
    monkeypatch.setattr(warp_installer, "_online_access_block_reason", lambda: None)
    monkeypatch.setattr(
        warp_installer,
        "_extract_wheel",
        mock.Mock(side_effect=RuntimeError("permission denied")),
    )

    result = warp_installer.install_warp()
    assert result.success is False
    assert "permission denied" in result.message


def test_default_install_target_is_this_addons_extensions_local(tmp_path, monkeypatch):
    """The only install directory is this add-on's own extensions/.local."""
    from fluidSim_warp_blender51 import warp_installer

    captured = {}

    def extension_path_user(package, *, path="", create=False):
        captured["package"] = package
        captured["path"] = path
        captured["create"] = create
        return str(tmp_path / ".local")

    bpy = types.ModuleType("bpy")
    bpy.utils = SimpleNamespace(extension_path_user=extension_path_user)
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(warp_installer, "__package__", "bl_ext.user_default.fluidsim_warp")

    assert warp_installer._default_install_target(create=False) == tmp_path / ".local"
    assert not (tmp_path / ".local").exists()
    assert captured == {
        "package": "bl_ext.user_default.fluidsim_warp",
        "path": ".local",
        "create": False,
    }
    assert not hasattr(warp_installer, "_loaded_warp_site_packages")


def test_shipped_wheel_lock_matches_the_release_lock():
    shipped = json.loads((ROOT / "warp_wheels.lock.json").read_text(encoding="utf-8"))
    release = json.loads((TOOLS_RELEASE / "wheels.lock.json").read_text(encoding="utf-8"))
    assert shipped == release
    assert shipped["warp_version"] == "1.19.0"


def test_preferences_offer_download_and_install_from_file_when_warp_is_missing(monkeypatch):
    preferences, _operator_instance = _operator(monkeypatch)
    monkeypatch.setattr(preferences, "foreign_warp_block_reason", lambda: None)
    monkeypatch.setattr(preferences, "get_installed_warp_info", lambda: (False, "missing"))
    monkeypatch.setattr(preferences, "owned_install_status", lambda: None)
    monkeypatch.setattr(preferences, "developer_override_active", lambda _path: False)
    operators = []

    class RecordingLayout:
        scale_y = 1.0

        def box(self):
            return self

        def row(self, **_kwargs):
            return self

        def label(self, **_kwargs):
            return None

        def prop(self, *_args, **_kwargs):
            return None

        def operator(self, identifier, **kwargs):
            operators.append((identifier, kwargs.get("text")))
            return SimpleNamespace()

    prefs = preferences.FLUIDSIM_AP_preferences.__new__(preferences.FLUIDSIM_AP_preferences)
    prefs.layout = RecordingLayout()
    prefs.draw(None)

    assert ("fluidsim.install_warp", "Install Warp") in operators
    assert ("fluidsim.install_warp_from_file", "Install from File") in operators
    assert preferences.FLUIDSIM_OT_install_warp_from_file in preferences.CLASSES


def test_install_from_file_operator_passes_the_chosen_wheel(tmp_path, monkeypatch):
    preferences, _operator_instance = _operator(monkeypatch)
    monkeypatch.setattr(
        preferences.bpy, "path", SimpleNamespace(abspath=lambda value: value), raising=False
    )
    calls = []

    def fake_install(**kwargs):
        calls.append(kwargs)
        return warp_result(success=False, message="not the locked Warp wheel")

    from fluidSim_warp_blender51.warp_installer import InstallResult as warp_result

    monkeypatch.setattr(preferences, "install_warp", fake_install)
    operator = preferences.FLUIDSIM_OT_install_warp_from_file.__new__(
        preferences.FLUIDSIM_OT_install_warp_from_file
    )
    operator.filepath = str(tmp_path / "warp.whl")
    operator.reports = []
    operator.report = lambda level, message: operator.reports.append((set(level), message))

    assert operator.execute(None) == {"CANCELLED"}
    assert calls[0]["wheel_file"] == str(tmp_path / "warp.whl")
    assert ({"ERROR"}, "not the locked Warp wheel") in operator.reports


def test_install_warp_fails_for_unsupported_platform(tmp_path, monkeypatch):
    """Verify install_warp returns failure for unsupported platforms."""
    from fluidSim_warp_blender51 import warp_installer

    _isolate_install(monkeypatch, tmp_path)
    monkeypatch.setattr(warp_installer, "_online_access_block_reason", lambda: None)
    monkeypatch.setattr(warp_installer, "_host_platform", lambda: None)

    result = warp_installer.install_warp()
    assert result.success is False
    assert "platform" in result.message.lower()


def _operator(monkeypatch):
    """Import the preferences operator against a stand-in bpy package."""
    bpy = types.ModuleType("bpy")
    bpy.__path__ = []
    props = types.ModuleType("bpy.props")
    props.BoolProperty = lambda **_kwargs: None
    props.EnumProperty = lambda **_kwargs: None
    props.StringProperty = lambda **_kwargs: None
    types_mod = types.ModuleType("bpy.types")
    types_mod.Operator = type("Operator", (), {})
    types_mod.AddonPreferences = type("AddonPreferences", (), {})
    utils = types.ModuleType("bpy.utils")
    bpy.app = SimpleNamespace(online_access=True, online_access_override=False)
    bpy.context = SimpleNamespace()
    bpy.props = props
    bpy.types = types_mod
    bpy.utils = utils
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setitem(sys.modules, "bpy.props", props)
    monkeypatch.setitem(sys.modules, "bpy.types", types_mod)
    monkeypatch.setitem(sys.modules, "bpy.utils", utils)
    monkeypatch.delitem(sys.modules, "fluidSim_warp_blender51.preferences", raising=False)
    from fluidSim_warp_blender51 import preferences

    operator = preferences.FLUIDSIM_OT_install_warp.__new__(
        preferences.FLUIDSIM_OT_install_warp
    )
    operator.force_reinstall = False
    operator.reports = []
    operator.report = lambda level, message: operator.reports.append((set(level), message))
    return preferences, operator


def test_install_warp_button_operator_stops_when_online_access_is_off(tmp_path, monkeypatch):
    """The Preferences button calls fluidsim.install_warp, not install_warp() directly."""
    from fluidSim_warp_blender51 import warp_installer

    preferences, operator = _operator(monkeypatch)
    assert preferences.FLUIDSIM_OT_install_warp.bl_idname == "fluidsim.install_warp"
    bpy = sys.modules["bpy"]
    bpy.app.online_access = False
    bpy.app.online_access_override = True
    _isolate_install(monkeypatch, tmp_path)
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = operator.invoke(None, None)

    assert result == {"CANCELLED"}
    assert any("Launch Blender without --offline-mode" in message for _level, message in operator.reports)
    download.assert_not_called()
    assert _snapshot(tmp_path) == {}


def test_install_warp_button_operator_second_press_writes_nothing(tmp_path, monkeypatch):
    """Invoking the button operator again reports success and does not write."""
    from fluidSim_warp_blender51 import warp_installer

    _seed_owned_warp(tmp_path, "1.19.0")
    before = _snapshot(tmp_path)
    _preferences, operator = _operator(monkeypatch)
    _isolate_install(monkeypatch, tmp_path)
    download = mock.Mock()
    extract = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)
    monkeypatch.setattr(warp_installer, "_extract_wheel", extract)

    result = operator.invoke(None, None)

    assert result == {"FINISHED"}
    assert any("already installed" in message.lower() for _level, message in operator.reports)
    download.assert_not_called()
    extract.assert_not_called()
    assert _snapshot(tmp_path) == before


def test_preferences_offer_repair_for_a_failed_owned_certified_runtime(monkeypatch):
    """A failed certified runtime probe exposes an explicit owned-copy repair."""
    preferences, _operator_instance = _operator(monkeypatch)
    monkeypatch.setattr(preferences, "foreign_warp_block_reason", lambda: None)
    monkeypatch.setattr(
        preferences,
        "get_installed_warp_info",
        lambda: (True, "Warp 1.19.0 (certified)"),
    )
    monkeypatch.setattr(preferences, "owned_install_status", lambda: "certified")
    monkeypatch.setattr(
        preferences,
        "probe_runtime",
        lambda: SimpleNamespace(
            last_error="RuntimeError: corrupted runtime",
            module_file="",
            warp_version="1.19.0",
        ),
    )
    monkeypatch.setattr(preferences, "configured_device", lambda: "cuda:0")
    monkeypatch.setattr(
        preferences,
        "runtime_status_for_device",
        lambda _selected, *, probe: (False, probe.last_error),
    )

    operators = []

    class RecordingLayout:
        def box(self):
            return self

        def row(self, **_kwargs):
            return self

        def label(self, **_kwargs):
            return None

        def prop(self, *_args, **_kwargs):
            return None

        def operator(self, identifier, **kwargs):
            properties = SimpleNamespace(force_reinstall=False)
            operators.append((identifier, kwargs, properties))
            return properties

    prefs = preferences.FLUIDSIM_AP_preferences.__new__(preferences.FLUIDSIM_AP_preferences)
    prefs.layout = RecordingLayout()
    prefs.draw(None)

    repair = next(call for call in operators if call[1].get("text") == "Repair Warp")
    assert repair[0] == "fluidsim.install_warp"
    assert repair[2].force_reinstall is True


def test_download_wheel_verifies_checksum():
    """Verify that _download_wheel rejects payloads with wrong checksums."""
    import tempfile

    from fluidSim_warp_blender51.warp_installer import _download_wheel

    with tempfile.TemporaryDirectory() as tmpdir:
        dest = pathlib.Path(tmpdir) / "test.whl"
        wrong_hash = "0" * 64

        class FakeResponse:
            def __init__(self, data):
                self.data = data
                self.pos = 0

            def read(self, size):
                chunk = self.data[self.pos:self.pos + size]
                self.pos += size
                return chunk

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        with mock.patch("fluidSim_warp_blender51.warp_installer.urlopen") as mock_urlopen:
            mock_urlopen.return_value = FakeResponse(b"fake wheel data")
            with pytest.raises(RuntimeError, match="checksum mismatch"):
                _download_wheel(
                    "https://example.com/test.whl",
                    dest,
                    expected_sha256=wrong_hash,
                    expected_size=len(b"fake wheel data"),
                )
        assert not dest.exists()
        assert not dest.with_name(dest.name + ".part").exists()


class _ScriptedServer:
    """Fake urlopen: each call plays the next scripted response.

    A script entry is ``(status, body, error)``: the response sends ``body``
    and then raises ``error`` (if any) instead of ending cleanly.
    """

    def __init__(self, payload: bytes, script):
        self.payload = payload
        self.script = list(script)
        self.ranges: list[str | None] = []

    def __call__(self, request, timeout=None):
        self.ranges.append(request.get_header("Range"))
        status, body, error = self.script.pop(0)
        offset = int(request.get_header("Range").split("=")[1].split("-")[0]) if status == 206 else 0
        content_range = f"bytes {offset}-{len(self.payload) - 1}/{len(self.payload)}"

        class Response:
            def __init__(self):
                self.status = status
                self.data = body
                self.pos = 0

            def getheader(self, name):
                return content_range if name == "Content-Range" else None

            def read(self, size):
                if self.pos >= len(self.data) and error is not None:
                    raise error
                chunk = self.data[self.pos:self.pos + size]
                self.pos += len(chunk)
                return chunk

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        return Response()


def test_download_wheel_resumes_after_a_connection_reset(tmp_path, monkeypatch):
    """A reset mid-download (WinError 10054 on a slow link) resumes with a Range request."""
    from fluidSim_warp_blender51 import warp_installer

    payload = bytes(range(256)) * 40_000  # ~10 MB, several chunks
    cut = 3 * 1024 * 1024 + 17
    server = _ScriptedServer(payload, [
        (200, payload[:cut], ConnectionResetError(10054, "connection reset")),
        (206, payload[cut:], None),
    ])
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)
    dest = tmp_path / "warp.whl"

    warp_installer._download_wheel(
        "https://files.pythonhosted.org/warp.whl",
        dest,
        expected_sha256=hashlib.sha256(payload).hexdigest(),
        expected_size=len(payload),
    )

    assert dest.read_bytes() == payload
    assert server.ranges == [None, f"bytes={cut}-"]


def test_download_wheel_restarts_when_the_server_ignores_range(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer

    payload = b"wheel-bytes" * 300_000
    cut = 2 * 1024 * 1024
    server = _ScriptedServer(payload, [
        (200, payload[:cut], ConnectionResetError(10054, "connection reset")),
        (200, payload, None),  # Range ignored: the whole file again.
    ])
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)
    dest = tmp_path / "warp.whl"

    warp_installer._download_wheel(
        "https://files.pythonhosted.org/warp.whl",
        dest,
        expected_sha256=hashlib.sha256(payload).hexdigest(),
        expected_size=len(payload),
    )

    assert dest.read_bytes() == payload


def test_download_wheel_gives_up_after_drops_without_progress(tmp_path, monkeypatch):
    """A dead link stops after the attempt limit, cleans up, and points at Install from File."""
    from fluidSim_warp_blender51 import warp_installer

    payload = b"x" * 1000
    attempts = warp_installer._DOWNLOAD_ATTEMPTS
    server = _ScriptedServer(payload, [
        (200, b"", ConnectionResetError(10054, "connection reset"))
    ] * attempts)
    monkeypatch.setattr(warp_installer, "urlopen", server)
    sleeps = []
    monkeypatch.setattr(warp_installer.time, "sleep", sleeps.append)
    dest = tmp_path / "warp.whl"

    with pytest.raises(RuntimeError, match="Install from File"):
        warp_installer._download_wheel(
            "https://files.pythonhosted.org/warp.whl",
            dest,
            expected_sha256=hashlib.sha256(payload).hexdigest(),
            expected_size=len(payload),
        )

    assert len(server.ranges) == attempts
    assert len(sleeps) == attempts - 1
    assert list(tmp_path.iterdir()) == []


def test_download_wheel_does_not_spin_on_a_short_clean_response(tmp_path, monkeypatch):
    """A response that ends early without an error counts as a failed attempt."""
    from fluidSim_warp_blender51 import warp_installer

    payload = b"y" * 1000
    attempts = warp_installer._DOWNLOAD_ATTEMPTS + 1
    server = _ScriptedServer(payload, [(200, payload[:10], None)] * attempts)
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)

    with pytest.raises(RuntimeError, match="kept dropping"):
        warp_installer._download_wheel(
            "https://files.pythonhosted.org/warp.whl",
            tmp_path / "warp.whl",
            expected_sha256=hashlib.sha256(payload).hexdigest(),
            expected_size=len(payload),
        )
    assert len(server.ranges) == attempts


def _locked_test_wheel(tmp_path):
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        archive.writestr("warp/__init__.py", '__version__ = "1.19.0"\n')
        archive.writestr("warp_lang-1.19.0.dist-info/METADATA", "Name: warp-lang\n")
    wheel_bytes = payload.getvalue()
    wheel = tmp_path / "download" / "warp_lang-1.19.0-py3-none-win_amd64.whl"
    wheel.parent.mkdir()
    wheel.write_bytes(wheel_bytes)
    info = mock.Mock(
        filename=wheel.name,
        sha256=hashlib.sha256(wheel_bytes).hexdigest(),
        size=len(wheel_bytes),
        url="https://files.pythonhosted.org/packages/locked/warp.whl",
        platform="windows-x64",
    )
    return wheel, info


def test_install_warp_from_a_local_wheel_needs_no_download_or_online_access(
    tmp_path, monkeypatch
):
    from fluidSim_warp_blender51 import warp_installer

    wheel, info = _locked_test_wheel(tmp_path)
    owned = tmp_path / "owned"
    _isolate_install(monkeypatch, owned)
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "cuda_driver_floor_reason", lambda _v: None)
    monkeypatch.setattr(
        warp_installer,
        "_online_access_block_reason",
        lambda: "Online access required to install Warp.",
    )
    download = mock.Mock()
    monkeypatch.setattr(warp_installer, "_download_wheel", download)

    result = warp_installer.install_warp(wheel_file=str(wheel))

    assert result.success is True, result.message
    assert result.version == "1.19.0"
    assert (owned / "warp" / "__init__.py").is_file()
    download.assert_not_called()
    assert wheel.is_file()  # The user's file is left where it was.


def test_install_warp_refuses_a_local_wheel_that_is_not_the_locked_one(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer

    wheel, info = _locked_test_wheel(tmp_path)
    wheel.write_bytes(wheel.read_bytes() + b"tampered")
    owned = tmp_path / "owned"
    _isolate_install(monkeypatch, owned)
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "cuda_driver_floor_reason", lambda _v: None)

    result = warp_installer.install_warp(wheel_file=wheel)

    assert result.success is False
    assert "is not the locked Warp wheel" in result.message
    assert info.filename in result.message
    assert not owned.exists()


def test_install_warp_reports_a_missing_local_wheel(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer

    _wheel, info = _locked_test_wheel(tmp_path)
    _isolate_install(monkeypatch, tmp_path / "owned")
    monkeypatch.setattr(warp_installer, "get_wheel_info_for_platform", lambda platform=None: info)
    monkeypatch.setattr(warp_installer, "cuda_driver_floor_reason", lambda _v: None)

    result = warp_installer.install_warp(wheel_file=tmp_path / "nope.whl")

    assert result.success is False
    assert "not the locked Warp wheel" in result.message


def test_download_wheel_rejects_non_https():
    """Verify that _download_wheel rejects non-HTTPS URLs."""
    import tempfile

    from fluidSim_warp_blender51.warp_installer import _download_wheel

    with tempfile.TemporaryDirectory() as tmpdir:
        dest = pathlib.Path(tmpdir) / "test.whl"
        with pytest.raises(RuntimeError, match="HTTPS"):
            _download_wheel(
                "http://example.com/test.whl",
                dest,
                expected_sha256="0" * 64,
                expected_size=100,
            )


def test_version_constants_match_lock():
    """Verify that version.py constants match the wheel lock."""
    from fluidSim_warp_blender51.version import CERTIFIED_WARP_DISTRIBUTION, CERTIFIED_WARP_VERSION

    lock = json.loads((TOOLS_RELEASE / "wheels.lock.json").read_text(encoding="utf-8"))
    assert lock["warp_version"] == CERTIFIED_WARP_VERSION
    assert lock["distribution_version"] == CERTIFIED_WARP_DISTRIBUTION


def test_shared_extensions_local_is_not_treated_as_owned(tmp_path, monkeypatch):
    """A Warp installation in the shared extensions/.local directory is NOT owned by FluidSim."""
    from fluidSim_warp_blender51 import warp_installer

    shared_extensions = tmp_path / "extensions"
    shared_local = shared_extensions / ".local"
    _seed_owned_warp(shared_local, "1.19.0")

    # Set up bpy stand-in with user_resource returning shared_extensions
    # but extension_path_user failing or returning None
    bpy = types.ModuleType("bpy")
    bpy.utils = SimpleNamespace(
        user_resource=lambda kind: str(shared_extensions) if kind == "EXTENSIONS" else None,
        extension_path_user=lambda package, path="", create=False: None,
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(warp_installer, "__package__", "bl_ext.user_default.fluidsim_warp")

    # _default_install_target must raise RuntimeError rather than falling back to shared .local
    with pytest.raises(RuntimeError, match="extension directory"):
        warp_installer._default_install_target()

    # _owned_candidates must NOT include shared_local
    assert shared_local not in warp_installer._owned_candidates()
    assert warp_installer.owned_install_status() is None
    assert warp_installer.is_certified_warp_installed() is False


def test_shared_extensions_local_warp_does_not_count_as_fluidsim_installed(tmp_path, monkeypatch):
    """Another add-on's Warp 1.19.0 in shared extensions/.local does not count as installed for FluidSim."""
    from fluidSim_warp_blender51 import warp_installer

    shared_extensions = tmp_path / "extensions"
    shared_local = shared_extensions / ".local"
    _seed_owned_warp(shared_local, "1.19.0")

    fluidsim_own_dir = shared_extensions / ".user" / "user_default" / "fluidsim_warp" / ".local"

    bpy = types.ModuleType("bpy")
    bpy.utils = SimpleNamespace(
        user_resource=lambda kind: str(shared_extensions) if kind == "EXTENSIONS" else None,
        extension_path_user=lambda package, path="", create=False: str(fluidsim_own_dir),
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(warp_installer, "__package__", "bl_ext.user_default.fluidsim_warp")

    # FluidSim's own directory is empty, but shared .local has Warp 1.19.0.
    # On the old buggy behavior, _owned_candidates() appended shared_local,
    # making is_certified_warp_installed() return True!
    # Under fixed behavior, it MUST return False and owned_install_status() must be None.
    assert shared_local not in warp_installer._owned_candidates()
    assert warp_installer.owned_install_status() is None
    assert warp_installer.is_certified_warp_installed() is False


def test_shared_extensions_local_target_is_refused_with_clear_error(tmp_path, monkeypatch):
    """If extension_path_user resolves to shared extensions/.local, refuse with clear error."""
    from fluidSim_warp_blender51 import warp_installer

    shared_extensions = tmp_path / "extensions"
    shared_local = shared_extensions / ".local"

    bpy = types.ModuleType("bpy")
    bpy.utils = SimpleNamespace(
        user_resource=lambda kind: str(shared_extensions) if kind == "EXTENSIONS" else None,
        extension_path_user=lambda package, path="", create=False: str(shared_local),
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(warp_installer, "__package__", "bl_ext.user_default.fluidsim_warp")

    with pytest.raises(RuntimeError, match="Refusing to write Warp into Blender's shared extensions directory"):
        warp_installer._default_install_target()


def test_warp_loaded_from_shared_extensions_local_is_flagged_as_foreign(tmp_path, monkeypatch):
    """If Warp was imported from shared extensions/.local, foreign_warp_block_reason flags it."""
    from fluidSim_warp_blender51 import warp_installer

    shared_extensions = tmp_path / "extensions"
    shared_local = shared_extensions / ".local"
    _seed_owned_warp(shared_local, "1.19.0")

    fluidsim_own_dir = shared_extensions / ".user" / "user_default" / "fluidsim_warp" / ".local"

    bpy = types.ModuleType("bpy")
    bpy.utils = SimpleNamespace(
        user_resource=lambda kind: str(shared_extensions) if kind == "EXTENSIONS" else None,
        extension_path_user=lambda package, path="", create=False: str(fluidsim_own_dir),
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    monkeypatch.setattr(warp_installer, "__package__", "bl_ext.user_default.fluidsim_warp")
    monkeypatch.setattr(warp_installer, "_user_site_warp_path", lambda: None)

    # Simulate sys.modules["warp"] loaded from shared_local
    fake_warp = types.ModuleType("warp")
    fake_warp.__file__ = str(shared_local / "warp" / "__init__.py")
    monkeypatch.setitem(sys.modules, "warp", fake_warp)

    reason = warp_installer.foreign_warp_block_reason()
    assert reason is not None
    assert "which FluidSim does not own" in reason
    assert str(shared_local) in reason


@pytest.mark.parametrize("authorized,matching,expected_controls", [
    (True, True, True),
    (False, True, False),
    (True, False, False),
])
def test_preferences_external_override_requires_authorized_loaded_path(
    tmp_path, monkeypatch, authorized, matching, expected_controls,
):
    from fluidSim_warp_blender51 import warp_discovery

    preferences, _ = _operator(monkeypatch)
    external = tmp_path / "external"
    (external / "warp").mkdir(parents=True)
    init = external / "warp" / "__init__.py"
    init.write_text("__version__ = '1.19.0'\n", encoding="utf-8")
    monkeypatch.setenv("FLUIDSIM_ALLOW_EXTERNAL_WARP", "1" if authorized else "0")
    # Apply through the real developer entry point, including the authorization check.
    monkeypatch.setattr(sys, "path", list(sys.path))
    warp_discovery.enable_developer_override(str(external))
    loaded = types.ModuleType("warp")
    loaded.__file__ = str(init if matching else tmp_path / "other" / "warp" / "__init__.py")
    monkeypatch.setitem(sys.modules, "warp", loaded)
    monkeypatch.setattr(preferences, "foreign_warp_block_reason",
                        lambda: "Warp loaded from a directory which FluidSim does not own")
    monkeypatch.setattr(preferences, "get_installed_warp_info", lambda: (False, ""))
    monkeypatch.setattr(preferences, "owned_install_status", lambda: None)
    probe = SimpleNamespace(last_error="", module_file=loaded.__file__, warp_version="1.19.0")
    monkeypatch.setattr(preferences, "probe_runtime", lambda: probe)
    monkeypatch.setattr(preferences, "configured_device", lambda: "cuda:0")
    monkeypatch.setattr(preferences, "runtime_status_for_device",
                        lambda _device, *, probe: (True, "CUDA ready"))
    calls = []

    class Layout:
        def box(self):
            return self
        def row(self, **kwargs):
            return self
        def label(self, **kwargs):
            calls.append(("label", kwargs.get("text")))
        def prop(self, owner, name, **kwargs):
            calls.append(("prop", name))
        def operator(self, name, **kwargs):
            calls.append(("operator", name))
            return SimpleNamespace(force_reinstall=False)

    prefs = preferences.FLUIDSIM_AP_preferences.__new__(preferences.FLUIDSIM_AP_preferences)
    prefs.developer_warp_path = str(external)
    prefs.layout = Layout()
    prefs.draw(None)

    assert (("prop", "device") in calls) is expected_controls
    assert (("operator", "fluidsim.refresh_runtime_probe") in calls) is expected_controls
    assert (("label", "Remove the other Warp copy first") in calls) is not expected_controls


def test_refresh_available_runtime_reschedules_deferred_prewarm(monkeypatch):
    from fluidSim_warp_blender51.runtime import prewarm_timer

    preferences, _ = _operator(monkeypatch)
    registered = []
    monkeypatch.setattr(sys.modules["bpy"].app, "timers", SimpleNamespace(
        is_registered=lambda callback: callback in registered,
        register=lambda callback, **kwargs: registered.append(callback),
    ), raising=False)
    probe = SimpleNamespace(available=True, cuda_devices=())
    monkeypatch.setattr(preferences, "probe_runtime", lambda **kwargs: probe)
    monkeypatch.setattr(preferences, "configured_device", lambda: "cuda:0")
    monkeypatch.setattr(preferences, "runtime_status_for_device",
                        lambda _device, *, probe: (True, "ready"))

    preferences._refresh_runtime(None)
    preferences._refresh_runtime(None)

    assert registered == [prewarm_timer._background_prewarm]


def _segmented_download(tmp_path, monkeypatch, payload, script):
    from fluidSim_warp_blender51 import warp_installer
    server = _ScriptedServer(payload, script)
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)
    dest = tmp_path / "segmented.whl"
    warp_installer._download_wheel(
        "https://files.pythonhosted.org/warp.whl", dest,
        expected_sha256=hashlib.sha256(payload).hexdigest(), expected_size=len(payload),
    )
    assert dest.read_bytes() == payload
    assert not dest.with_name(dest.name + ".part").exists()
    return server


def test_productive_sub_megabyte_interruptions_complete(tmp_path, monkeypatch):
    payload = bytes(range(256)) * 8192 + b"end"
    segments = [payload[i:i + 65_536] for i in range(0, len(payload), 65_536)]
    script = [(200 if i == 0 else 206, segment, ConnectionResetError())
              for i, segment in enumerate(segments)]
    server = _segmented_download(tmp_path, monkeypatch, payload, script)
    assert len(server.ranges) > 8


@pytest.mark.parametrize("segment_size", [1, 65_536, 1024 * 1024 - 1, 1024 * 1024])
def test_productive_segment_boundaries_reset_no_progress(tmp_path, monkeypatch, segment_size):
    payload = b"x" * (segment_size * 10 + 1)
    script = [(200 if i == 0 else 206, payload[i:i + segment_size], ConnectionResetError())
              for i in range(0, len(payload), segment_size)]
    _segmented_download(tmp_path, monkeypatch, payload, script)


def test_productive_recovery_resets_no_progress_streak(tmp_path, monkeypatch):
    script = [(200, b"", ConnectionResetError())] * 7
    script += [(200, b"a", ConnectionResetError())]
    script += [(206, b"", ConnectionResetError())] * 7
    script += [(206, b"b", None)]
    _segmented_download(tmp_path, monkeypatch, b"ab", script)


def test_http_200_restarts_without_high_water_progress_are_bounded(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer
    payload = b"x" * (2 * 1024 * 1024)
    server = _ScriptedServer(payload, [(200, payload[:1024 * 1024], ConnectionResetError())] * 10)
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)
    with pytest.raises(RuntimeError, match="Install from File"):
        warp_installer._download_wheel(
            "https://files.pythonhosted.org/warp.whl", tmp_path / "warp.whl",
            expected_sha256=hashlib.sha256(payload).hexdigest(), expected_size=len(payload),
        )
    assert len(server.ranges) == 9  # Productive first response, then eight stalled attempts.
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("content_range", [None, "bytes 0-9/20", "bytes 10-19/21", "nonsense"])
def test_resumed_download_rejects_wrong_content_range(tmp_path, monkeypatch, content_range):
    from fluidSim_warp_blender51 import warp_installer
    part = tmp_path / "wheel.part"
    part.write_bytes(b"a" * 10)
    response = mock.MagicMock()
    response.status = 206
    response.getheader.return_value = content_range
    response.__enter__.return_value = response
    response.read.side_effect = [b"b" * 10, b""]
    monkeypatch.setattr(warp_installer, "urlopen", lambda *a, **kw: response)
    with pytest.raises(RuntimeError, match="Content-Range"):
        warp_installer._download_range("https://example.com/wheel", part, 10, 20, None)
    assert part.read_bytes() == b"a" * 10


@pytest.mark.parametrize("declared_end,body,error,expected_exception", [
    (10, b"b" * 10, None, RuntimeError),  # Understated range end.
    (19, b"b" * 11, None, RuntimeError),  # Oversized body.
    (19, b"b" * 4, None, OSError),  # Clean EOF before the promised end.
    (19, b"b" * 4, ConnectionResetError(), ConnectionResetError),
])
def test_partial_response_enforces_declared_body_boundary(
    tmp_path, monkeypatch, declared_end, body, error, expected_exception,
):
    from fluidSim_warp_blender51 import warp_installer
    part = tmp_path / "wheel.part"
    part.write_bytes(b"a" * 10)
    response = mock.MagicMock()
    response.status = 206
    response.getheader.return_value = f"bytes 10-{declared_end}/20"
    response.__enter__.return_value = response
    response.read.side_effect = [body, error] if error else [body, b""]
    monkeypatch.setattr(warp_installer, "urlopen", lambda *a, **kw: response)
    with pytest.raises(expected_exception):
        warp_installer._download_range("https://example.com/wheel", part, 10, 20, None)
    if len(body) <= declared_end - 9:
        assert part.read_bytes() == b"a" * 10 + body  # Interrupted bytes remain resumable.


def test_smaller_partial_response_continues_to_locked_digest(tmp_path, monkeypatch):
    from fluidSim_warp_blender51 import warp_installer
    payload = b"abcdefghij"
    ranges = []
    def server(request, **kwargs):
        ranges.append(request.get_header("Range"))
        offset = 0 if ranges[-1] is None else int(ranges[-1][6:-1])
        body = payload[offset:offset + 3]
        response = mock.MagicMock()
        response.status = 206
        response.getheader.return_value = f"bytes {offset}-{offset + len(body) - 1}/{len(payload)}"
        response.__enter__.return_value = response
        response.read.side_effect = [body, b""]
        return response
    monkeypatch.setattr(warp_installer, "urlopen", server)
    monkeypatch.setattr(warp_installer.time, "sleep", lambda _s: None)
    dest = tmp_path / "wheel.whl"
    warp_installer._download_wheel(
        "https://example.com/wheel", dest,
        expected_sha256=hashlib.sha256(payload).hexdigest(), expected_size=len(payload),
    )
    assert dest.read_bytes() == payload
    assert ranges == [None, "bytes=3-", "bytes=6-", "bytes=9-"]


@pytest.mark.parametrize("omitted", ["fluidsim.install_warp", "fluidsim.install_warp_from_file", None])
def test_native_preferences_acceptance_observes_both_operator_calls(omitted):
    """Mutation control: removing either helper call must prevent UI acceptance."""
    import ast
    source = pathlib.Path(__file__).resolve().parents[2] / "tests/acceptance/blender_installer_preferences_acceptance.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    selected = [node for node in ast.walk(tree)
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                and node.name in {"buttons", "_ObservedLayout"}]
    native_calls = []
    class NativeLayout:
        def row(self, **kwargs):
            return self
        def operator(self, identifier, **kwargs):
            native_calls.append(identifier)
            return SimpleNamespace()
    required = {"fluidsim.install_warp", "fluidsim.install_warp_from_file"}
    def product_helper(layout, text):
        row = layout.row(align=True)
        row.scale_y = 1.5
        for identifier in sorted(required - {omitted}):
            row.operator(identifier, text=text)
    namespace = {"original_buttons": product_helper,
                 "state": {"controls": False, "operators": set()},
                 "_INSTALL_OPERATORS": required}
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), str(source), "exec"), namespace)
    namespace["buttons"](NativeLayout())
    assert namespace["state"]["controls"] is (omitted is None)
    assert native_calls == sorted(required - {omitted})
