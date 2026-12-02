# FSPT-101 — Extend exact Final handoff to persistent assets and channels

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Exact-state handoff across main/worker ownership is a high-risk FD task. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-060](FSPT-060.md), [FSPT-063](FSPT-063.md), [FSPT-080](FSPT-080.md), [FSPT-098](FSPT-098.md) |
| Advisory effort | [75, 155] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/final_handoff.py
2. fluidSim_warp_blender51/fspt/viewport_backend.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. fluidSim_warp_blender51/blender/fspt_bridge.py
5. tests/render/test_fspt_final_handoff.py
6. tests/render/test_fspt_final_handoff_lifetime.py

## Work steps

1. Extend the existing checked viewport-to-worker Final handoff to the accepted per-asset and normal/attribute records.
2. Acquire the same device arbiter, stop new viewport submissions, pin the exact valid live/cache state and retire all required viewport readers before transfer.
3. Add unavailable-frame, same-frame different-state, pending source, concurrent Final and selected-route controls without renderer-owned stepping.

## Proven completion gate

1. Final receives the exact requested accepted source/state with no latest-only frame drop.
2. The established playback/output owners alone prepare or restore frames.
3. All old geometry/transport readers retire safely before the worker owns replacement resources.

## Outputs

1. Extend exact Final handoff to persistent assets and channels implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-101/final-expanded-handoff-controls.json
2. artifacts/fspt-execution/FSPT-101/exact-state-transfer-ledger.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_bridge.py
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/final_handoff.py
4. file:fluidSim_warp_blender51/fspt/viewport_backend.py
5. file:tests/render/test_fspt_final_handoff.py
6. file:tests/render/test_fspt_final_handoff_lifetime.py
7. source:final-handoff
8. source:viewport-broker

**Negative control:** Request a frame whose available publication belongs to another live/cache state with the same timeline label; Final must fail or wait under existing owner policy, never relabel it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
