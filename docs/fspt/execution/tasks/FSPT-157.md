# FSPT-157 — Render foam with its owned channel and authored material

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Foam is one independently reviewable species once the particle primitive boundary exists. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-154](FSPT-154.md), [FSPT-138](FSPT-138.md), [FSPT-147](FSPT-147.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/blender/materials.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/acceptance/blender_whitewater_truth_acceptance.py
5. tests/render/test_fspt_material_translation.py

## Work steps

1. Bind the foam channel's actual source identity, geometry/radius/opacity and default material without editing the generator.
2. Carry foam through scene capture and shading with the authored roughness/emission inputs.
3. Add foam-only and foam-plus-surface visibility/occlusion fixtures and empty-channel transitions.
4. Record species-specific counts, hashes and resulting coverage.

## Proven completion gate

1. Requested foam remains visible; default roughness 0.75 and emission strength 0.03 are preserved from materials.py where that default is selected.
2. Foam source/visibility errors cannot be hidden by a correct surface image.
3. No generation of another species certifies foam.

## Outputs

1. FSPT-157 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-157.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-157.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/acceptance/blender_whitewater_truth_acceptance.py
5. file:tests/render/test_fspt_material_translation.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Zero or swap only the foam payload while other channels continue; foam-specific coverage/count controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
