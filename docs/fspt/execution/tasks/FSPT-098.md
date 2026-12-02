# FSPT-098 — Share assets and fairly arbitrate multiple views and scenes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Global fairness, resource sharing and Final priority require FD architectural reasoning. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-066](FSPT-066.md), [FSPT-075](FSPT-075.md), [FSPT-097](FSPT-097.md) |
| Advisory effort | [75, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/scheduler.py
2. fluidSim_warp_blender51/fspt/viewport_backend.py
3. fluidSim_warp_blender51/blender/fspt_device_runtime.py
4. fluidSim_warp_blender51/fspt/viewport.py
5. tests/render/test_fspt_scheduler.py
6. tests/render/test_fspt_viewport_backend.py

## Work steps

1. Share accepted immutable scene assets among views while keeping camera/history/image state per view and a single device-wide allocation/submission budget.
2. Extend fair service across independent scenes without creating per-view hidden geometry pools or duplicating the same source capture.
3. Add two-scene/two-view queues, withdrawn waiters, Final priority and changing eligibility controls.

## Proven completion gate

1. All views on one device share the same one-quantum arbiter and two-generation budget.
2. Same-scene views reuse accepted geometry and perform one source capture per accepted source generation.
3. Continuously eligible views receive service in the declared bounded fairness fixture; canceled/dead views cannot block the queue.

## Outputs

1. Share assets and fairly arbitrate multiple views and scenes implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-098/multiview-sharing-controls.json
2. artifacts/fspt-execution/FSPT-098/arbiter-fairness-trace.jsonl

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/fspt/scheduler.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:fluidSim_warp_blender51/fspt/viewport_backend.py
5. file:tests/render/test_fspt_scheduler.py
6. file:tests/render/test_fspt_viewport_backend.py
7. source:device-arbiter
8. source:viewport-broker

**Negative control:** Keep one view continuously pending while another republishes rapidly; the first must not starve or cause a hidden second in-flight quantum.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
