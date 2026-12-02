"""Bind independent FSPT report checks to the workload actually dispatched."""

import json
import subprocess
from pathlib import Path

import pytest

from tools import run_production_gate as gate
from tools.gate import fspt_evidence


SCRIPT = "tests/acceptance/blender_fspt_async_live_acceptance.py"
MARKER = "FSPT-ASYNC-LIVE-PASS"


@pytest.fixture
def owned_gate(monkeypatch, tmp_path):
    run = tmp_path / "qualification" / "owned-invocation"
    run.mkdir(parents=True)
    monkeypatch.setattr(gate, "ROOT", tmp_path)
    monkeypatch.setattr(gate, "_RUN_DIRECTORY", run)
    monkeypatch.setattr(gate, "_FSPT_REPORTS", {})
    monkeypatch.setattr(gate, "STEP_TIMES", [])
    return run


def test_direct_lane_checks_and_records_the_actual_invocation(monkeypatch, owned_gate):
    report = owned_gate / "live.json"
    invocation = ["--", "--states", "240", "--soak-seconds", "600",
                  "--json-out", str(report)]
    checked = []

    def validate(*_args, invocation=None):
        checked.append(invocation)
        return {}

    def process(command, **_kwargs):
        report.write_text('{"status":"VERIFIED"}', encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, MARKER + "\n")

    monkeypatch.setattr(fspt_evidence, "validate_report", validate)
    monkeypatch.setattr(gate.subprocess, "run", process)
    gate._run("Live", ["blender", "--python", SCRIPT, *invocation], expect_marker=MARKER)

    assert checked == [invocation]
    receipt = json.loads(report.with_suffix(".receipt.json").read_text())
    assert receipt["invocation"] == invocation


def test_batch_lane_checks_its_exact_per_script_arguments(monkeypatch, owned_gate):
    expected = []
    checked = []

    def validate(*_args, invocation=None):
        checked.append(invocation)
        return {}

    def process(command, **_kwargs):
        spec_path, results_path = map(Path, command[-2:])
        entry, = json.loads(spec_path.read_text())["entries"]
        expected.append(entry["args"])
        report = Path(entry["args"][entry["args"].index("--json-out") + 1])
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text('{"status":"VERIFIED"}', encoding="utf-8")
        results_path.write_text(json.dumps([{"script": SCRIPT, "passed": True}]))
        return subprocess.CompletedProcess(command, 0, "BATCH-COMPLETE\n")

    monkeypatch.setattr(fspt_evidence, "validate_report", validate)
    monkeypatch.setattr(gate.subprocess, "run", process)
    gate._run_acceptance_batch("blender", {}, [
        ("Live", SCRIPT, ("--states", "240", "--soak-seconds", "600"), MARKER),
    ])

    assert checked == expected
    assert gate._fspt_report_manifest()[SCRIPT]["invocation"] == expected[0]


def test_retained_invocation_cannot_change_with_caller_list(monkeypatch, owned_gate):
    report = owned_gate / "live.json"
    report.write_text('{"status":"VERIFIED"}', encoding="utf-8")
    invocation = ["--states", "240", "--soak-seconds", "600"]
    expected = list(invocation)
    monkeypatch.setattr(fspt_evidence, "validate_report", lambda *_args, **_kwargs: {})

    gate._record_fspt_report("Live", SCRIPT, report, invocation=invocation)
    invocation[-1] = "0"

    assert gate._fspt_report_manifest()[SCRIPT]["invocation"] == expected
    assert json.loads(report.with_suffix(".receipt.json").read_text())["invocation"] == expected
