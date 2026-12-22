"""Fail-closed evidence checks, deliberately independent of Blender and Warp."""
import math


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def validate_instrumented_solver(expected, actual):
    require(expected is None or actual is expected,
            "solver was replaced during instance-instrumented playback")


def validate_particle_snapshot(size, finite, *, initial=False):
    require(finite and (initial or size > 0), "empty or nonfinite particle state")


def validate_receipts(cfg, code, child, lease):
    require(code == 0, f"Blender gate exit {code}")
    require(isinstance(child, dict) and isinstance(lease, dict), "missing/malformed receipt")
    require(child.get("ok") is True, "child did not complete successfully")
    for key in ("run_id", "demo", "mode"):
        require(child.get(key) == cfg[key], f"child {key} mismatch")
    require(child.get("warp") == cfg["warp_full_version"], "wrong Warp release")
    require(child.get("device") == "cuda:0", "wrong GPU device")
    require(child.get("lease_id") and child["lease_id"] == lease.get("id"), "lease identity mismatch")
    require(lease.get("label") == cfg["lease_label"], "lease label mismatch")
    require(lease.get("cls") == "exclusive" and lease.get("state") == "released"
            and lease.get("verdict") == "clean" and type(lease.get("exit_code")) is int
            and lease["exit_code"] == 0 and positive(lease.get("gpu_samples"))
            and not lease.get("monitor_errors") and not lease.get("contamination"),
            "lease is not a clean sampled exclusive completion")


def validate_playback(initial_frame, frames, times, states, hashes):
    expected = list(range(initial_frame + 1, initial_frame + frames + 1))
    require(frames > 0 and states == expected, "solver did not advance every requested frame")
    require(len(times) == frames and all(positive(t) for t in times), "invalid timing samples")
    require(len(hashes) == 2 and hashes[0] != hashes[1], "particle state did not change")


def validate_result(cfg, result):
    mode = cfg["mode"]
    reps = cfg["reps"]
    runs = result["runs"]
    if mode != "hook":
        expected = 2 if mode == "check" else 1 if mode == "hostprofile" else reps
        require(len(runs) == expected, "incomplete benchmark repetitions")
        if mode == "stages":
            for row in runs:
                require(row["final"]["hash"] == row["final_synced"]["hash"],
                        "instrumentation changed the simulation output")
                require(positive(row["stage_calls_per_frame"].get("step_frame"))
                        and positive(row["stage_calls_per_frame"].get("pressure.solve_pcg")),
                        "stage instrumentation did not observe required solver work")
        if mode == "kernels":
            for row in runs:
                require(row["kernel_calls_per_frame"] and
                        any(positive(v) for v in row["kernel_ms_per_frame"].values()),
                        "no GPU timing records")
        return
    hook = cfg["hook_name"]
    if hook == "b_krylov":
        rows = result.get("solves", [])
        require([r["frame"] for r in rows] == sorted(cfg.get("targets", [10, 40, 80])),
                "missing pressure target frames")
        for row in rows:
            require(positive(row["unknowns"]) and positive(row["rhs_l2"]), "empty pressure system")
            variants = row["variants"]
            require("addon_solve_pcg" in variants, "missing pressure baseline")
            if cfg["version"] == "1.20":
                require("krylov_jacobi" in variants, "missing Krylov variant")
                if "multigrid" in row["preconditioner"].lower():
                    require("krylov_multigrid_compact" in variants, "missing compact Krylov variant")
            for name, v in variants.items():
                require(not v.get("error") and positive(v.get("ms_median")),
                        f"invalid pressure variant {name}")
                residual = v.get("true_residual_l2")
                require(type(residual) in (int, float) and math.isfinite(residual) and
                        0 <= residual <= row["atol_l2"], f"pressure residual out of tolerance: {name}")
    elif hook == "c_scan":
        require(len(result.get("scan", [])) == 7 and len(result.get("dots", [])) == 3,
                "incomplete scan/dot coverage")
        for row in result["scan"]:
            require(row.get("default_verified") is True, "incorrect default scan")
            if cfg["version"] == "1.20":
                require(row.get("temp_storage_verified") is True, "incorrect/missing reused scan")
        for row in result["dots"]:
            require(row["array_inner"].get("verified") is True, "incorrect dot product")
            if cfg["version"] == "1.20":
                require(row.get("tiled_dot", {}).get("verified") is True, "incorrect/missing tiled dot")
    elif hook == "d_vec":
        require(len(result.get("vec", [])) == 4 and
                all(r.get("verified") is True for r in result["vec"]), "incomplete/incorrect vec probe")
    elif hook == "g_scan_ab":
        require(len(result.get("pairs", [])) == reps and result.get("same_output") is True
                and positive(result.get("patched_calls")) and
                all(positive(r.get("patched_calls")) for r in result["pairs"]),
                "scan A/B did not exercise the patch with matching output")
    else:
        raise RuntimeError(f"unvalidated hook: {hook}")
