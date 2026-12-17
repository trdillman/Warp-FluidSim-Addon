import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.mark.parametrize(
    ("verdict", "status", "exit_code"),
    [(True, "ok", 0), (False, "failed", 1), (None, "error", 1)],
)
def test_m1_benchmark_retains_a_report_and_fails_closed(tmp_path, monkeypatch, verdict, status, exit_code):
    # Match the script's environment defaults without letting its import modify
    # unrelated Warp tests.
    monkeypatch.setenv("FLUIDSIM_WARP_RUNTIME", "1.19")
    monkeypatch.setattr("sys.dont_write_bytecode", True)
    path = Path(__file__).resolve().parents[2] / "tools" / "fspt_rt" / "m1_gate_bench.py"
    run = runpy.run_path(str(path))["run"]
    output = tmp_path / "verdict.json"

    def benchmark(_args, _out):
        if verdict is None:
            raise RuntimeError("synthetic runtime error")
        run.__globals__["REPORT"]["g1"] = {"pass": verdict}

    monkeypatch.setitem(run.__globals__, "main", benchmark)
    assert run(SimpleNamespace(out=output)) == exit_code
    report = json.loads(output.read_text())
    assert report["status"] == status
    if verdict is None:
        assert "synthetic runtime error" in report["traceback"]
    else:
        assert report["g1"]["pass"] is verdict
