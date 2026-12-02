# FSPT-160 — Translate required world graphs and rotated HDR environments

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | World textures and rotations share graph/color semantics but need directional capture and invalidation. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-134](FSPT-134.md), [FSPT-152](FSPT-152.md), [FSPT-133](FSPT-133.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/fspt/backend.py
5. tests/render/test_fspt_material_translation.py
6. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Bind the exact required world graph nodes, HDR input colorspace, strength and rotation from FSPT-126.
2. Evaluate directional world radiance through owned immutable texture/graph records; preserve constant Background behavior.
3. Implement the required mapping orientation/rotation and update shading identity for world/image edits.
4. Compare known cardinal directions, rotated highlights and HDR values against independent reference samples.

## Proven completion gate

1. Required world nodes and rotations have individual observed semantics; unsupported nodes remain explicit errors.
2. HDR environment radiance is linear, unclamped and transformed once.
3. Rotation changes illumination and background coherently without geometry rebuild.

## Outputs

1. FSPT-160 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-160.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-160.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_fspt_optical_acceptance.py
6. file:tests/render/test_fspt_material_translation.py
7. writer:appearance-scene
8. writer:fspt-backend
9. writer:fspt-contracts
10. writer:fspt-integrator

**Negative control:** Flip longitude, apply rotation twice or clamp an HDR texel; cardinal-direction/linear-value controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
