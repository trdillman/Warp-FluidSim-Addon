"""Run harness.py in background Blender under an exclusive, local blender-gate lease.

usage: bl.py LABEL WARP(1.19|1.20) DEMO MODE [key=json ...]
"""
import json
import os
import subprocess
import sys
import uuid

from validation import require, validate_receipts
from pathlib import Path

REPO = Path(os.environ.get("WARP120_REPO") or Path(__file__).resolve().parents[2]).resolve()
OUT = Path(os.environ.get("WARP120_OUT") or REPO / "artifacts" / "warp120").resolve()


def run(label, version, demo, mode, max_seconds=1800, cls="exclusive", **extra):
    require(not set(extra) - {"reps", "frames", "wide", "hook", "targets", "cache_suffix"},
            "unknown or protected config key")
    require(version in ("1.19", "1.20"), "invalid Warp version")
    require(cls == "exclusive", "timing probes require an exclusive lease")
    require(label and Path(label).name == label and label not in (".", ".."), "invalid label")
    require(mode in ("check", "stages", "kernels", "hostprofile", "hook"), "invalid mode")
    sys.path.insert(0, str(REPO))
    from tools.runtime import warp_runtime
    runtime = warp_runtime.resolve(version, repo=REPO)
    OUT.mkdir(parents=True, exist_ok=True)
    # Reserve each label atomically; never overwrite potentially useful evidence.
    with (OUT / f"{label}.reserved").open("x", encoding="utf-8"):
        pass
    run_id = uuid.uuid4().hex
    cfg = {"repo": str(REPO), "demo": demo, "mode": mode, "out": str(OUT / f"{label}.json"),
           "cache": str(OUT / "cache" / f"feature-{version}{extra.pop('cache_suffix', '')}"),
           "reps": 1, "wide": None, **extra}
    require(type(cfg["reps"]) is int and cfg["reps"] > 0, "reps must be positive")
    for suffix in (".json", ".lease.json", ".log"):
        require(not (OUT / f"{label}{suffix}").exists(), "existing evidence; choose a new label")
    cfg.update(run_id=run_id, version=version, warp_full_version=runtime.full_version,
               warp_site=str(runtime.site), lease_label="w120-" + label + "-" + run_id)
    if mode == "hook":
        cfg["hook_name"] = Path(cfg["hook"]).stem
    env = dict(os.environ, FLUIDSIM_WARP_RUNTIME=version, PYTHONDONTWRITEBYTECODE="1")
    runtime.apply(env)
    env["BLENDER_USER_EXTENSIONS"] = str(OUT / "profiles" / run_id)
    env["WARP_CACHE_PATH"] = cfg["cache"]
    env.pop("PYTHONPATH", None)
    command = ["bgate", "run", "--class", cls, "--local", "--max-seconds", str(max_seconds),
               "--label", cfg["lease_label"], "--report", str(OUT / f"{label}.lease.json"), "--",
               "--background", "--factory-startup", "--python-exit-code", "1", "--python",
               str(Path(__file__).with_name("harness.py")), "--", json.dumps(cfg)]
    with (OUT / f"{label}.log").open("x", encoding="utf-8") as log:
        code = subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    try:
        child = json.loads((OUT / f"{label}.json").read_text(encoding="utf-8"))
        lease = json.loads((OUT / f"{label}.lease.json").read_text(encoding="utf-8"))
        validate_receipts(cfg, code, child, lease)
    except Exception as exc:
        raise RuntimeError(f"{label}: rejected (exit={code}); see {OUT}: {exc}") from exc
    print(f"{label}: verified clean completion", flush=True)
    return True


if __name__ == "__main__":
    label, version, demo, mode = sys.argv[1:5]
    extra = {k: json.loads(v) for k, v in (a.split("=", 1) for a in sys.argv[5:])}
    run(label, version, demo, mode, **extra)
