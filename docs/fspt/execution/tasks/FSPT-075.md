# FSPT-075 — Account for acceleration, scratch and shading capacity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Opaque native allocation and overlapping resource ownership demand FD review. |
| Phase / milestones | M3/M5 / M3, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-060](FSPT-060.md), [FSPT-066](FSPT-066.md), [FSPT-070](FSPT-070.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/device_scene.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/device_backend.py
4. fluidSim_warp_blender51/fspt/async_backend.py
5. tests/render/test_fspt_persistent_assets.py
6. tests/render/test_fspt_device_backend.py

## Work steps

1. Extend existing explicit geometry accounting with a coherent renderer allocation ledger for acceleration estimates/observations, scratch, shading, launch state and overlapping replacements.
2. Distinguish explicit known bytes from allocator/native opaque observed allocations instead of claiming GeometryArrayBudget is total VRAM.
3. Add admission, double-count prevention, retired-capacity and allocation-failure controls.

## Proven completion gate

1. Every owned allocation category has one owner and one accounting path; unknown allocator bytes remain explicitly observed/unknown.
2. Retired and overlapping replacements remain charged until actual retirement.
3. No local budget is misreported as proof of the frozen combined 80% physical-VRAM limit.

## Outputs

1. Account for acceleration, scratch and shading capacity implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-075/renderer-capacity-ledger.json
2. artifacts/fspt-execution/FSPT-075/allocation-accounting-controls.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/async_backend.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/device_backend.py
4. file:fluidSim_warp_blender51/fspt/device_scene.py
5. file:tests/render/test_fspt_device_backend.py
6. file:tests/render/test_fspt_persistent_assets.py
7. source:resource-budget

**Negative control:** Hide a retained scratch allocation from the candidate ledger; reconciliation with allocation events must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
