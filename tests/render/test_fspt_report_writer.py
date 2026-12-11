"""Host controls for FSPT checkpoint publication and the owned Live GUI exit."""
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


ACCEPTANCE = Path(__file__).resolve().parents[1] / "acceptance"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ACCEPTANCE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def base(monkeypatch):
    # The acceptance fixture imports Blender for its render probes.
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "mathutils", SimpleNamespace(Vector=object))
    monkeypatch.setattr(sys, "path", sys.path.copy())
    return load_script("blender_fspt_acceptance")


@pytest.mark.skipif(sys.platform != "win32", reason="Windows replacement sharing semantics")
def test_checkpoint_recovers_after_reader_releases_destination(base, tmp_path, monkeypatch):
    path = tmp_path / "acceptance.json"
    base.checkpoint(path, {}, "previous")
    replace = Path.replace
    with path.open(encoding="utf-8") as reader:
        def release_after_denial(pending, target):
            try:
                return replace(pending, target)
            except PermissionError:
                assert json.load(reader) == {"stage": "previous"}
                reader.close()
                raise

        monkeypatch.setattr(Path, "replace", release_after_denial)
        base.checkpoint(path, {}, "next")
        assert reader.closed, "The native reader never blocked replacement"

    assert json.loads(path.read_text()) == {"stage": "next"}
    assert not path.with_suffix(".json.tmp").exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows replacement sharing semantics")
def test_persistent_reader_preserves_previous_and_pending_checkpoints(base, tmp_path):
    path = tmp_path / "acceptance.json"
    base.checkpoint(path, {}, "previous")
    with path.open(encoding="utf-8"), pytest.raises(PermissionError):
        base.checkpoint(path, {}, "next")
    assert json.loads(path.read_text()) == {"stage": "previous"}
    assert json.loads(path.with_suffix(".json.tmp").read_text()) == {"stage": "next"}


@pytest.mark.parametrize(("script", "cls"), [
    ("blender_fspt_live_acceptance", "LiveAcceptance"),
    ("blender_fspt_async_live_acceptance", "AsyncLiveAcceptance"),
])
def test_live_exits_when_failure_report_cannot_be_published(script, cls, monkeypatch, capsys):
    live = load_script(script)
    run = object.__new__(getattr(live, cls))
    run.frozen_payload = None
    run.report = {}
    run.stage = "observe"
    run.path = Path("acceptance.json")

    def denied(path, report):
        raise PermissionError("locked report")

    run.base = SimpleNamespace(write_report=denied)
    monkeypatch.setattr(os, "_exit", sys.exit)
    with pytest.raises(SystemExit) as stopped:
        try:
            raise RuntimeError("original timer failure")
        except RuntimeError:
            run.fail()

    assert stopped.value.code == 1
    assert run.report["status"] == "FAILED"
    output = capsys.readouterr()
    assert "original timer failure" in output.out + output.err
    assert "locked report" in output.out + output.err


def test_cleanup_failure_does_not_prevent_original_failure_report(tmp_path, monkeypatch):
    live = load_script("blender_fspt_live_acceptance")
    run = object.__new__(live.LiveAcceptance)
    def failed_cleanup():
        raise RuntimeError("cleanup broke")
    run.frozen_payload = SimpleNamespace(stop=failed_cleanup)
    run.report, run.stage, run.path = {}, "live", tmp_path / "failure.json"
    run.base = SimpleNamespace(write_report=lambda path, report: path.write_text(json.dumps(report)))
    monkeypatch.setattr(os, "_exit", sys.exit)
    with pytest.raises(SystemExit) as stopped:
        try:
            raise AssertionError("original fixed-key assertion")
        except AssertionError:
            run.fail()
    assert stopped.value.code == 1
    report = json.loads(run.path.read_text())
    assert report["status"] == "FAILED" and "original fixed-key assertion" in report["error"]
    assert "cleanup broke" in str(report["cleanup_errors"])


def test_closed_stdout_does_not_prevent_failed_status_persistence(tmp_path, monkeypatch):
    live = load_script("blender_fspt_live_acceptance")
    run = object.__new__(live.LiveAcceptance)
    run.frozen_payload = None
    run.report, run.stage, run.path = {}, "live", tmp_path / "failure.json"
    run.base = SimpleNamespace(write_report=lambda path, report: path.write_text(json.dumps(report)))
    def closed(*args, **kwargs):
        raise BrokenPipeError("controller stdout closed")
    monkeypatch.setattr(live, "print", closed, raising=False)
    monkeypatch.setattr(os, "_exit", sys.exit)
    with pytest.raises(SystemExit) as stopped:
        try:
            raise AssertionError("original fixed-key assertion")
        except AssertionError:
            run.fail()
    assert stopped.value.code == 1
    report = json.loads(run.path.read_text())
    assert report["status"] == "FAILED" and "original fixed-key assertion" in report["error"]
    assert "controller stdout closed" in str(report["persistence_errors"])
