# FSPT-071 — Preserve geometry reuse under camera and shading edits

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Existing reuse must be extended coherently rather than reimplemented; frontier integration is appropriate. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-066](FSPT-066.md), [FSPT-068](FSPT-068.md) |
| Advisory effort | [55, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/fspt_scene.py
3. fluidSim_warp_blender51/blender/fspt_device_scene.py
4. fluidSim_warp_blender51/fspt/backend.py
5. fluidSim_warp_blender51/fspt/device_backend.py
6. tests/render/test_fspt_persistent_assets.py
7. tests/render/test_fspt_static_viewport_contract.py

## Work steps

1. Extend existing static-capture and geometry reuse to per-asset records and the new normal/attribute channels.
2. Classify camera/integrator/world/light/material edits separately from geometry-affecting displacement and attribute changes.
3. Use work counters to assert no geometry extraction/hash/upload/build on unchanged draws and ordinary radiance-only edits.

## Proven completion gate

1. Camera, world/light and non-displacing material edits reuse existing geometry/acceleration.
2. Resolution edits touch image storage only.
3. A displacement edit is classified as geometry and cannot reuse stale positions.

## Outputs

1. Preserve geometry reuse under camera and shading edits implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-071/per-asset-reuse-counters.json
2. artifacts/fspt-execution/FSPT-071/change-classification-controls.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/blender/fspt_scene.py
4. file:fluidSim_warp_blender51/fspt/backend.py
5. file:fluidSim_warp_blender51/fspt/device_backend.py
6. file:tests/render/test_fspt_persistent_assets.py
7. file:tests/render/test_fspt_static_viewport_contract.py
8. source:blender-capture-cache
9. source:persistent-assets

**Negative control:** Mark a geometry-affecting material displacement as shading-only in a control and require stale-geometry detection.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
