# FSPT-066 — Represent persistent static and fluid asset records

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The record itself is bounded integration, but all ownership changes need FD review. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-064](FSPT-064.md) |
| Advisory effort | [65, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/device_backend.py
4. fluidSim_warp_blender51/fspt/device_scene.py
5. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Introduce the reviewed persistent per-asset record behind the existing aggregate reference path using stable existing asset identities.
2. Retain unchanged static arrays/acceleration while replacing only affected dynamic records, with explicit ownership and byte accounting.
3. Add duplicate identity, owner replacement, absent asset and stale-record reuse controls.

## Proven completion gate

1. Static asset IDs and retained resources survive unrelated fluid changes.
2. Replacement owners cannot inherit old asset eligibility solely by object name or count.
3. All active and retired records are reachable from an explicit ownership ledger.

## Outputs

1. Represent persistent static and fluid asset records implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-066/persistent-record-controls.json
2. artifacts/fspt-execution/FSPT-066/asset-owner-ledger.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/device_backend.py
4. file:fluidSim_warp_blender51/fspt/device_scene.py
5. file:tests/render/test_fspt_persistent_assets.py
6. source:device-scene
7. source:persistent-assets

**Negative control:** Replace an object with a new owner having the same name/counts; reuse of the old record must be rejected.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
