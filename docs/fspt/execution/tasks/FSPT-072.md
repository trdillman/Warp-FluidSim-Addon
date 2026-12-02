# FSPT-072 — Update instance transforms without rebuilding unchanged geometry

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Instance identity and transformed geometry reuse require frontier integration and FD review. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-050](FSPT-050.md), [FSPT-064](FSPT-064.md), [FSPT-066](FSPT-066.md), [FSPT-070](FSPT-070.md) |
| Advisory effort | [65, 135] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/backend.py
4. fluidSim_warp_blender51/fspt/device_backend.py
5. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Use stable original/parent/persistent-path instance identity and separate instance transform revisions.
2. Update qualified instance data or only affected baked positions in the software reference while retaining source geometry.
3. Cover identical transforms on distinct instances, reflected/nonuniform transforms, instance removal and original-object replacement.

## Proven completion gate

1. Distinct instance paths cannot alias one asset owner even with equal transforms.
2. Transform-only edits preserve unchanged base geometry and correct world normal/winding semantics.
3. Every instance remains present in nearest-hit/material queries.

## Outputs

1. Update instance transforms without rebuilding unchanged geometry implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-072/instance-transform-controls.json
2. artifacts/fspt-execution/FSPT-072/instance-resource-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/device_backend.py
5. file:tests/render/test_fspt_persistent_assets.py
6. source:fspt-scene-translator
7. source:persistent-assets

**Negative control:** Create two identical transforms with different persistent instance paths, then remove one; the remaining instance must remain correct and the removed one must vanish.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
