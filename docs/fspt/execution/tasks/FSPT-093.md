# FSPT-093 — Add solver-deadline-aware renderer admission

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Scheduler policy affects solver interference and starvation, requiring FD design and independent review. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-045](FSPT-045.md), [FSPT-075](FSPT-075.md) |
| Advisory effort | [75, 155] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/scheduler.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/fspt/viewport_backend.py
4. tests/render/test_fspt_scheduler.py
5. tests/runtime/test_fspt_device_runtime.py

## Work steps

1. Define the measured solver-deadline and memory-headroom inputs to the existing device arbiter without moving solver scheduling into FSPT.
2. Admit trace/copy/build candidates only against explicit bounded cost estimates and remaining headroom; report a budget shortfall when useful work cannot fit.
3. Add early, late, invalid-clock, stale-cost and no-budget controls while preserving Final and viewport ownership.

## Proven completion gate

1. At most one trace quantum is in flight per device, and admission never lowers solver/surface fidelity.
2. Missed deadline or insufficient capacity denies optional work before materialization.
3. Priority is treated as a hint; overlong indivisible work is not claimed safe merely because its stream priority is lower.

## Outputs

1. Add solver-deadline-aware renderer admission implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-093/deadline-admission-contract.json
2. artifacts/fspt-execution/FSPT-093/scheduler-budget-controls.json

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#solver-first-execution
2. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#live-scheduling-and-history
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#4-quality-presets-and-the-joint-live-gate

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/fspt/scheduler.py
3. file:fluidSim_warp_blender51/fspt/viewport_backend.py
4. file:tests/render/test_fspt_scheduler.py
5. file:tests/runtime/test_fspt_device_runtime.py
6. source:device-arbiter

**Negative control:** Supply an overdue solver deadline and a stale optimistic cost estimate; the candidate cannot enqueue unlimited work or claim deadline compliance.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
