# FSPT-053 — Validate complete device packets before scene acceptance

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | GPU validation and candidate commit are a high-risk safety/correctness seam. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-046](FSPT-046.md), [FSPT-042](FSPT-042.md), [FSPT-047](FSPT-047.md), [FSPT-050](FSPT-050.md), [FSPT-043](FSPT-043.md) |
| Advisory effort | [65, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/device_surface.py
2. fluidSim_warp_blender51/fspt/surface_pool.py
3. fluidSim_warp_blender51/fspt/device_scene_kernels.py
4. fluidSim_warp_blender51/fspt/device_backend.py
5. tests/render/test_fspt_device_backend.py
6. tests/surface/test_device_surface.py

## Work steps

1. Extend bounded GPU validation to positions, indices, normals, attributes, material mappings, active counts and device/layout identity.
2. Return bounded validation metadata without full-scene readback and commit only after the corresponding copy/validation event.
3. Add malformed stride, out-of-range index, NaN, count overflow and wrong-context controls.

## Proven completion gate

1. Invalid arrays cannot become accepted GPU scene input.
2. Validation reads only active ranges and its status belongs to the exact submitted generation.
3. No unbounded or whole-scene host readback is introduced for ordinary validation.

## Outputs

1. Validate complete device packets before scene acceptance implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-053/packet-validation-controls.json
2. artifacts/fspt-execution/FSPT-053/validation-readback-budget.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_backend.py
2. file:fluidSim_warp_blender51/fspt/device_scene_kernels.py
3. file:fluidSim_warp_blender51/fspt/surface_pool.py
4. file:fluidSim_warp_blender51/sim/device_surface.py
5. file:tests/render/test_fspt_device_backend.py
6. file:tests/surface/test_device_surface.py
7. source:device-scene
8. source:surface-pool

**Negative control:** Inject an out-of-range index and nonfinite required attribute after a valid copy; candidate acceptance must fail without damaging the prior eligible owned scene.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
