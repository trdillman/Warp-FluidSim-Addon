# FSPT-107 — Qualify native multiview sharing and fair service

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Actual views and device-wide contention are needed to establish the claimed shared-resource behavior. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-098](FSPT-098.md), [FSPT-100](FSPT-100.md), [FSPT-103](FSPT-103.md), [FSPT-085](FSPT-085.md), [FSPT-033](FSPT-033.md), [FSPT-028](FSPT-028.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [75, 155] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_viewport_backend_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend the existing acceptance runner to two simultaneously eligible FSPT views and a second scene, with distinct cameras and independently changing demand.
3. Measure per-view completion/service gaps, shared capture/build counts and device-wide in-flight/geometry-capacity counters under the frozen bounded fixture.
4. Show actual image updates in each view while withdrawing/reintroducing one consumer and pausing another.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Every continuously eligible view receives service; no dead waiter or rapidly publishing sibling causes starvation.
2. One device has at most one trace quantum and two total geometry generations, with no hidden per-view geometry pool.
3. Same-source views share capture/geometry while retaining independent camera/history output.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify native multiview sharing and fair service implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-107/native-multiview-fairness.json
2. artifacts/fspt-execution/FSPT-107/per-view-service-events.jsonl
3. artifacts/fspt-execution/FSPT-107/shared-resource-counters.json
4. artifacts/fspt-execution/FSPT-107/multiview-original.png
5. artifacts/fspt-execution/FSPT-107/multiview-service.mp4
6. artifacts/fspt-execution/FSPT-107/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:multiview

**Negative control:** Keep one view continuously ready while a sibling republishes and another view closes; the continuously ready view must still complete useful work.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
