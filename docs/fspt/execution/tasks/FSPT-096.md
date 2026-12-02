# FSPT-096 — Budget indivisible copy and acceleration work separately

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cross-stage scheduling and measurement attribution require FD review. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-057](FSPT-057.md), [FSPT-075](FSPT-075.md), [FSPT-093](FSPT-093.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/scheduler.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/surface_pool.py
4. tests/render/test_fspt_scheduler.py
5. tests/render/test_fspt_device_async.py

## Work steps

1. Expose separately measured copy/build/refit completion cost and source-lease queue delay to admission rather than estimating them from trace batches.
2. Reserve a bounded candidate slot and headroom for indivisible operations; distinguish cold compilation/allocation growth from steady work.
3. Add overlong build, saturated copy queue, underestimated cost and no-useful-work controls with truthful diagnostics.

## Proven completion gate

1. Reducing trace batch size cannot falsely certify an overlong acceleration build.
2. Copy admission has no unbounded queue behind unrelated renderer work.
3. Measured timing categories retain their distinct clock meanings and do not sum overlapping events as serial wall cost.

## Outputs

1. Budget indivisible copy and acceleration work separately implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-096/indivisible-admission-controls.json
2. artifacts/fspt-execution/FSPT-096/copy-build-cost-schema.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_backend.py
2. file:fluidSim_warp_blender51/fspt/scheduler.py
3. file:fluidSim_warp_blender51/fspt/surface_pool.py
4. file:tests/render/test_fspt_device_async.py
5. file:tests/render/test_fspt_scheduler.py
6. source:backend-lifetime
7. source:device-arbiter

**Negative control:** Use a short trace estimate with an intentionally long build; the indivisible-work guard must deny or truthfully report the shortfall.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
