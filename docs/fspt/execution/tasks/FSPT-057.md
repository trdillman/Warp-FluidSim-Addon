# FSPT-057 — Order source copies without waiting behind tracing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cross-stream ownership is inherently high risk and needs FD implementation and review. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-045](FSPT-045.md), [FSPT-053](FSPT-053.md) |
| Advisory effort | [65, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/device_surface.py
2. fluidSim_warp_blender51/fspt/surface_pool.py
3. fluidSim_warp_blender51/blender/fspt_device_bridge.py
4. tests/surface/test_device_surface.py
5. tests/render/test_fspt_surface_pool.py

## Work steps

1. Extend the qualified producer/transfer stream contract to all new channels after capacity and copy admission are reserved.
2. Ensure the source lease waits for producer-ready, releases on copy-complete and has no dependency on unrelated trace/build completion.
3. Add checked event-order controls and record source-lease queue delay separately from copy duration.

## Proven completion gate

1. Source acquisition occurs after destination reservation and bounded copy admission.
2. Producer storage cannot be overwritten before copy-complete and can be reused before tracing ends.
3. Every source dependency is retained through its actual copy use.

## Outputs

1. Order source copies without waiting behind tracing implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-057/copy-dependency-controls.json
2. artifacts/fspt-execution/FSPT-057/producer-lease-stage-records.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_bridge.py
2. file:fluidSim_warp_blender51/fspt/surface_pool.py
3. file:fluidSim_warp_blender51/sim/device_surface.py
4. file:tests/render/test_fspt_surface_pool.py
5. file:tests/surface/test_device_surface.py
6. source:surface-pipeline
7. source:surface-pool

**Negative control:** Hold a long renderer read while completing a copy, then attempt producer reuse; allowed reuse must depend on copy-complete only.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
