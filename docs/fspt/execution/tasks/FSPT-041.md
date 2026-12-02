# FSPT-041 — Capture evaluated normals and required attribute domains

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded extraction is suitable for frontier integration once the schema is frozen; the memory boundary remains high risk. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. tests/render/test_fspt_contracts.py
4. tests/render/test_fspt_device_scene_capture.py

## Work steps

1. Extend the existing evaluated capture to retain required data layers and declared corner/vertex normals and attributes in owned immutable arrays.
2. Preserve material assignment, reflection/winding and temporary to_mesh release on success and every failure.
3. Add split-normal, missing-layer, remapped-corner and mutation-after-capture controls.

## Proven completion gate

1. Captured arrays obey the approved domains/counts and cannot alias mutable Blender mesh storage.
2. Required missing data selects documented fallback/refusal instead of invented values.
3. Every allocated evaluated mesh is released on all tested exits.

## Outputs

1. Capture evaluated normals and required attribute domains implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-041/evaluated-channel-controls.json
2. artifacts/fspt-execution/FSPT-041/owned-array-contract.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:tests/render/test_fspt_contracts.py
4. file:tests/render/test_fspt_device_scene_capture.py
5. source:fspt-scene-translator

**Negative control:** Mutate or clear source mesh data after capture; owned snapshot values and material correspondence must remain unchanged.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
