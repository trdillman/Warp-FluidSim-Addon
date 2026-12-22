"""Release-version expectations for the effect-authoring acceptance probe.

The probe imports Blender. These tests load only its version helper, with a
stub ``bpy``, and check the candidate metadata directly.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from fluidSim_warp_blender51.version import CERTIFIED_WARP_VERSION, VERSION_STRING

PROBE = (
    Path(__file__).resolve().parents[1]
    / "acceptance"
    / "blender_effect_authoring_update_acceptance.py"
)


def _probe(monkeypatch):
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace())
    spec = importlib.util.spec_from_file_location(
        "effect_authoring_update_acceptance_under_test", PROBE
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_package(root: Path, version: str, warp: str, manifest_version: str | None = None):
    parts = tuple(int(part) for part in version.split("."))
    declared = version if manifest_version is None else manifest_version
    root.mkdir()
    (root / "version.py").write_text(
        f"VERSION = {parts}\n"
        "VERSION_STRING = '.'.join(str(part) for part in VERSION)\n"
        f"CERTIFIED_WARP_VERSION = {warp!r}\n",
        encoding="utf-8",
    )
    (root / "blender_manifest.toml").write_text(
        f'version = "{declared}"\n',
        encoding="utf-8",
    )


def test_candidate_metadata_supplies_addon_and_warp_versions(monkeypatch):
    probe = _probe(monkeypatch)
    assert probe.expected_release_versions(
        probe.CANDIDATE_PACKAGE, probe.CANDIDATE_PACKAGE, environ={}
    ) == (VERSION_STRING, CERTIFIED_WARP_VERSION)


def test_blank_env_overrides_keep_the_release_metadata(monkeypatch):
    probe = _probe(monkeypatch)
    environ = {
        probe.EXPECTED_VERSION_ENV: "  ",
        probe.EXPECTED_WARP_VERSION_ENV: "",
    }
    assert probe.expected_release_versions(
        probe.CANDIDATE_PACKAGE, probe.CANDIDATE_PACKAGE, environ=environ
    ) == (VERSION_STRING, CERTIFIED_WARP_VERSION)


def test_env_overrides_replace_candidate_metadata(monkeypatch, tmp_path):
    probe = _probe(monkeypatch)
    candidate = tmp_path / "candidate"
    install = tmp_path / "install"
    _write_package(candidate, "4.1.0", "1.19.0")
    _write_package(install, "9.0.0", "1.2.3")
    version, warp = probe.expected_release_versions(
        install,
        candidate,
        environ={
            probe.EXPECTED_VERSION_ENV: "9.0.0",
            probe.EXPECTED_WARP_VERSION_ENV: " 1.2.3 ",
        },
    )
    assert (version, warp) == ("9.0.0", "1.2.3")


def test_installed_version_must_match_the_candidate_without_an_override(monkeypatch, tmp_path):
    probe = _probe(monkeypatch)
    candidate = tmp_path / "candidate"
    install = tmp_path / "install"
    _write_package(candidate, "4.1.0", "1.19.0")
    _write_package(install, "2.1.1", "1.17.0")
    with pytest.raises(AssertionError, match="does not match expected '4.1.0'"):
        probe.expected_release_versions(install, candidate, environ={})


def test_manifest_must_match_version_string(monkeypatch, tmp_path):
    probe = _probe(monkeypatch)
    package = tmp_path / "package"
    _write_package(package, "4.1.0", "1.19.0", manifest_version="2.1.1")
    with pytest.raises(AssertionError, match="does not match VERSION_STRING '4.1.0'"):
        probe.expected_release_versions(package, package, environ={})


def test_probe_compares_the_install_and_warp_to_derived_expectations():
    source = PROBE.read_text(encoding="utf-8")
    assert "expected_release_versions(loaded_root, CANDIDATE_PACKAGE)" in source
    assert "wp.__version__ == expected_warp" in source
    assert '== "2.1.1"' not in source
    assert '== "1.17.0"' not in source
