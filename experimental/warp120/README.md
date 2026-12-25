# Warp 1.20 feature study (prototypes, not for merging)

Measurement harness and throwaway prototypes behind the study of which Warp 1.20
features are worth adding. Nothing here is imported by the add-on, and the pinned
Warp version is unchanged.

Needs Blender 5.2, a CUDA GPU, blender-gate (`bgate`) and the reusable Warp runtime
(`tools/runtime`). This branch starts at `origin/master`, which does not have the
runtime yet: point `WARP120_REPO` at a checkout that does.

```
python experimental/warp120/bl.py LABEL 1.20 dam_break stages reps=5
python experimental/warp120/run_a.py SUFFIX exclusive
python experimental/warp120/run_bcd.py SUFFIX exclusive
```

| file | what it measures |
|---|---|
| `harness.py` | drives a shipped demo in background Blender (stages, kernels, host profile, hooks) |
| `b_krylov.py` | `KrylovSolve` on the add-on's pressure operator and V-cycle vs `solve_pcg` |
| `c_scan.py` | `array_scan` with and without `temp_storage`; dot-product repeatability |
| `d_vec.py` | `vec3` vs `vec4` traffic with wide array access on and off |
| `g_scan_ab.py` | whole-frame A/B of a reused scan buffer |

Hooks run with `... bl.py LABEL 1.20 dam_break hook hook='"<path to hook>"'`.

## Evidence contract

Use a fresh LABEL/SUFFIX for every campaign; existing labels are reserved to
avoid overwriting evidence. Only exclusive, local, sampled clean leases are
accepted. A missing report, nonzero Blender exit, stale or mismatched receipt,
wrong Warp import, invalid timing, non-advancing solver, empty output, or
missing required probe work aborts the campaign with a nonzero exit. Stage and
Krylov measurements also reject a solver replacement during instance
instrumentation. The Krylov variants use the add-on's configured iteration
budget. Keep the JSON, lease receipt and log together. The child's `ok` alone
is not a verdict.
Optional graph capability errors are recorded as errors, never as successful
graph timings. No result is a production release qualification.

Run the pure evidence regressions from the repository root:

```
python -m unittest discover -s experimental/warp120
```

Then rerun A/B/C/D and G on Blender 5.2 with both local runtime versions and
fresh labels. Review the raw results and graph-specific errors before adopting
any features. The production addon and runtime pins are unchanged.
