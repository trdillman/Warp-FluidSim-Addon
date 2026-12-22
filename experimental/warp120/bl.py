"""Run harness.py in background Blender under an exclusive, local blender-gate lease.

usage: bl.py LABEL WARP(1.19|1.20) DEMO MODE [key=json ...]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(os.environ.get("WARP120_REPO") or Path(__file__).resolve().parents[2])
OUT = Path(os.environ.get("WARP120_OUT") or REPO / "artifacts" / "warp120")


def run(label, version, demo, mode, max_seconds=1800, cls="exclusive", **extra):
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = {"repo": str(REPO), "demo": demo, "mode": mode, "out": str(OUT / f"{label}.json"),
           "cache": str(OUT / "cache" / f"feature-{version}{extra.pop('cache_suffix', '')}"),
           "reps": 1, "wide": None, **extra}
    env = dict(os.environ, FLUIDSIM_WARP_RUNTIME=version, PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPATH", None)
    (OUT / f"{label}.json").unlink(missing_ok=True)
    command = ["bgate", "run", "--class", cls, "--local", "--max-seconds", str(max_seconds),
               "--label", "w120-" + label, "--report", str(OUT / f"{label}.lease.json"), "--",
               "--background", "--factory-startup", "--python",
               str(Path(__file__).with_name("harness.py")), "--", json.dumps(cfg)]
    with (OUT / f"{label}.log").open("w", encoding="utf-8") as log:
        code = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    verdict = None
    lease = OUT / f"{label}.lease.json"
    if lease.exists():
        verdict = json.loads(lease.read_text(encoding="utf-8")).get("verdict")
    result = OUT / f"{label}.json"
    ok = json.loads(result.read_text(encoding="utf-8")).get("ok") if result.exists() else None
    print(f"{label}: exit={code} ok={ok} lease={verdict}", flush=True)
    return ok


if __name__ == "__main__":
    label, version, demo, mode = sys.argv[1:5]
    extra = {k: json.loads(v) for k, v in (a.split("=", 1) for a in sys.argv[5:])}
    run(label, version, demo, mode, **extra)
