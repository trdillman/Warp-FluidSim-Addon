# FSPT-068 — Map per-asset hits to global shading data

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Index mapping is bounded once contracts are frozen, but silent image errors justify FD review. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-066](FSPT-066.md), [FSPT-047](FSPT-047.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. fluidSim_warp_blender51/fspt/device_scene.py
3. fluidSim_warp_blender51/fspt/device_backend.py
4. fluidSim_warp_blender51/fspt/backend.py
5. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Bind local primitive indices to exact accepted global material and normal/attribute records.
2. Handle reordered assets, object-linked materials and identical geometry with differing assignments without duplicate geometry upload.
3. Add cross-asset offset, missing material, zero-face prefix and table-growth controls.

## Proven completion gate

1. Every accepted hit resolves to the same material/attribute values as the aggregate reference.
2. A shading-only change updates affected shading state without geometry rebuild.
3. Removed or empty assets cannot leave stale table entries reachable by tracing.

## Outputs

1. Map per-asset hits to global shading data implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-068/asset-shading-map-controls.json
2. artifacts/fspt-execution/FSPT-068/hit-material-correspondence.npz

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/device_backend.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_persistent_assets.py
6. source:device-scene
7. source:ray-query

**Negative control:** Shift one asset material offset while leaving its geometry correct; distinct emissive regions must expose the error.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
