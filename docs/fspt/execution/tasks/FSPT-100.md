# FSPT-100 — Keep paused refinement histories independent per view

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Per-view state isolation is bounded but touches image correctness, requiring FD review. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-071](FSPT-071.md), [FSPT-076](FSPT-076.md), [FSPT-098](FSPT-098.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/viewport.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. tests/render/test_fspt_viewport.py
5. tests/render/test_fspt_state_age.py

## Work steps

1. Extend paused refinement to share accepted scene assets while each view pins its own camera and radiance history.
2. Reset only affected histories on real fluid/radiance changes and preserve original source state/age through repeated draws.
3. Add camera edit in one view, shared light edit, timeline-only change and resume publication controls.

## Proven completion gate

1. Paused refinement performs zero solver steps and repeated samples never increment distinct solved-state counts.
2. One view camera edit cannot corrupt another view history.
3. Shared radiance edits reset every affected view while geometry remains reusable.

## Outputs

1. Keep paused refinement histories independent per view implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-100/paused-multiview-history-controls.json
2. artifacts/fspt-execution/FSPT-100/history-source-tuples.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_state_age.py
5. file:tests/render/test_fspt_viewport.py
6. source:viewport-history

**Negative control:** Advance only timeline labels or repeat paused samples; fresh-state accounting must remain unchanged.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
