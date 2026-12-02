# FSPT-102 — Preserve ownership through Final cancellation and failure

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Failure handling spans thread/native lifetimes and requires FD reasoning. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-061](FSPT-061.md), [FSPT-095](FSPT-095.md), [FSPT-101](FSPT-101.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/final_handoff.py
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. fluidSim_warp_blender51/fspt/async_backend.py
4. tests/render/test_fspt_final_failure_holds.py
5. tests/render/test_fspt_final_engine_transitions.py

## Work steps

1. Extend existing failed/canceled Final holds to per-asset resources, new channels and selected output transport.
2. Acknowledge cancellation at the bounded submission boundary, quarantine obsolete results and keep all unfinished native owners until checked retirement.
3. Add failure before handoff, after partial dispatch, during completion and during restoration with resume controls.

## Proven completion gate

1. Cancellation stops future submissions without pretending to preempt a running kernel.
2. Acknowledgment and GPU drain are separate recorded outcomes.
3. Viewport recovery cannot acquire resources still held by a canceled Final job, and frame restoration remains with its current owner.

## Outputs

1. Preserve ownership through Final cancellation and failure implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-102/final-cancel-failure-controls.json
2. artifacts/fspt-execution/FSPT-102/cancel-ack-drain-schema.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/async_backend.py
3. file:fluidSim_warp_blender51/fspt/final_handoff.py
4. file:tests/render/test_fspt_final_engine_transitions.py
5. file:tests/render/test_fspt_final_failure_holds.py
6. source:backend-lifetime
7. source:final-handoff

**Negative control:** Cancel after dispatch and fail retirement while dropping the render engine object; retained owners must still fence reuse.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
