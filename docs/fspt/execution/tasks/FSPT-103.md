# FSPT-103 — Validate expanded completion identity before presentation

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This is integration of new state into established provenance, with FD review to prevent stale relabeling. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-056](FSPT-056.md), [FSPT-066](FSPT-066.md), [FSPT-097](FSPT-097.md), [FSPT-100](FSPT-100.md) |
| Advisory effort | [60, 125] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/viewport.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. fluidSim_warp_blender51/blender/fspt_bridge.py
5. tests/render/test_fspt_viewport.py
6. tests/render/test_fspt_engine_boundary.py

## Work steps

1. Extend immutable submitted/completed provenance with the newly accepted channel/asset/capability revisions and selected backend/transport identity.
2. Recheck current owner/source/view/route eligibility at presentation while preserving eligible lagging current-session images with their actual age.
3. Add delayed old-epoch, LIVE-to-CACHE, changed material/attribute/camera and route-switch controls using the existing verifier boundary.

## Proven completion gate

1. Completed pixels retain their submitted source/build/material/camera/settings tuple.
2. Same frame or numeric generation cannot override owner/source/capability incompatibility.
3. The authoritative solver-completion clock remains the age origin; optional work cannot move it forward.

## Outputs

1. Validate expanded completion identity before presentation implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-103/expanded-completion-controls.json
2. artifacts/fspt-execution/FSPT-103/submitted-completed-presented-tuples.jsonl

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_bridge.py
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/viewport.py
5. file:tests/render/test_fspt_engine_boundary.py
6. file:tests/render/test_fspt_viewport.py
7. source:blender-engine
8. source:viewport-lifecycle

**Negative control:** Complete a pre-edit GPU job after a capability/attribute change at the same timeline frame; it must be rejected for the changed submitted/current identity.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
