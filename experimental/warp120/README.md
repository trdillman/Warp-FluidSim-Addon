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
