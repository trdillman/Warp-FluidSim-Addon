# FSPT-045 — Reserve bounded capture before optional materialization

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Lifetime and capacity admission must be implemented at the common seam with independent FD review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-040](FSPT-040.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_bridge.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/fspt/device_scene.py
4. fluidSim_warp_blender51/fspt/surface_pool.py
5. tests/render/test_fspt_surface_pool.py
6. tests/render/test_fspt_device_bridge.py

## Work steps

1. Extend existing GeometryArrayBudget and pool admission to cover the ordinary route before FSPT-only extraction, attribute assembly or source leasing.
2. Keep only newest immutable source metadata after denial and reacquire through the owner at the next eligible boundary.
3. Instrument materialization, copy, lease and capture-hash call counters in the denied/full-pool controls.

## Proven completion gate

1. Denied admission performs zero optional materializations, source leases, device copies and full-content hashes.
2. No descriptor retains or dereferences an expired producer pointer.
3. Active plus candidate plus retired generations never exceed two.

## Outputs

1. Reserve bounded capture before optional materialization implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-045/early-admission-controls.json
2. artifacts/fspt-execution/FSPT-045/denied-work-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_bridge.py
2. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:fluidSim_warp_blender51/fspt/surface_pool.py
5. file:tests/render/test_fspt_device_bridge.py
6. file:tests/render/test_fspt_surface_pool.py
7. source:device-scene
8. source:surface-pool

**Negative control:** Fill both slots with one active and one retired reader-held generation, then advance producer state; capture must be denied before producer access.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
