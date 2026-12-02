# FSPT-038 — Freeze geometry channel and shading-data handoff

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This shared schema controls appearance, geometry and ownership; it requires frontier architecture and independent review. |
| Phase / milestones | M2/M3 / M2, M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-036](FSPT-036.md) |
| Advisory effort | [55, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/device_surface.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/device_scene.py
4. fluidSim_warp_blender51/blender/fspt_scene.py
5. fluidSim_warp_blender51/blender/fspt_device_scene.py

## Work steps

1. Specify per-corner versus per-vertex evaluated normal/attribute domains, stable triangle correspondence, material slot mapping and transform/winding rules using the current packet and SceneSnapshot seams.
2. Define required channel revisions, typed layouts, capacities, owners and byte accounting before extending the positions/index-only DeviceSurfacePacket.
3. Have surface, backend and appearance owners accept the same contract; record unsupported content as explicit evaluated fallback and export FSPT-038.

## Proven completion gate

1. Normals distinguish geometric orientation from evaluated shading normals; no implicit face-forward conversion is permitted.
2. Every required attribute declares domain, interpolation, default/fallback semantics and revision ownership.
3. World-space producer positions and evaluated object transforms are composed exactly once; correspondence tolerances match the frozen contract.

## Outputs

1. Reviewed geometry-channel contract exported as FSPT-038; no native acceptance claim.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-038/scene-channel-contract.json
2. artifacts/fspt-execution/FSPT-038/scene-channel-review.md

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#geometry-reuse-and-change-keys
2. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#7-compatibility-inventory-and-required-product-endpoints

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/device_scene.py
5. file:fluidSim_warp_blender51/sim/device_surface.py
6. interface:scene-channel-contract

**Negative control:** Walk a reflected nonuniform transform, corner-normal split and equal-count rewire through the contract; reject any ambiguous domain or material lookup.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
