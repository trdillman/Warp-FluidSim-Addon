# FSPT-047 — Preserve triangle material correspondence in device scenes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The implementation is bounded by the frozen channel contract but needs independent FD review for silent image corruption. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-041](FSPT-041.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_scene.py
2. fluidSim_warp_blender51/fspt/device_scene.py
3. fluidSim_warp_blender51/fspt/device_backend.py
4. tests/render/test_fspt_device_scene.py
5. tests/render/test_fspt_device_scene_capture.py

## Work steps

1. Extend the current single-material device-reference restriction only through the reviewed stable triangle/material correspondence.
2. Honor evaluated object-linked and mesh-linked material assignments and retain explicit fallback for unsupported mappings.
3. Add reordered triangle, multi-slot, invalid-slot and attribute-only assignment controls.

## Proven completion gate

1. Indices and material mapping match exactly after the declared stable correspondence.
2. Material reassignment cannot address a stale or neighboring asset material table.
3. Unsupported mappings produce a visible evaluated-route reason.

## Outputs

1. Preserve triangle material correspondence in device scenes implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-047/device-material-mapping-controls.json
2. artifacts/fspt-execution/FSPT-047/triangle-correspondence.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/fspt/device_backend.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:tests/render/test_fspt_device_scene.py
5. file:tests/render/test_fspt_device_scene_capture.py
6. source:device-scene
7. source:fspt-scene-translator

**Negative control:** Swap two material IDs without changing geometry; an emissive diagnostic render or assignment comparison must detect the error.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
