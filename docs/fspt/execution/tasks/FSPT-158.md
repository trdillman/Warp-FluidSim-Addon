# FSPT-158 — Render spray with its owned channel and authored material

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Spray has separable size/coverage and emission semantics that require its own evidence. |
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

1. Bind spray's actual source/radius/attribute/visibility semantics from the native inventory.
2. Render the species with its selected material and preserve the default roughness/emission values when applicable.
3. Add separated droplets against dark/bright backgrounds and spray-only/empty transitions.
4. Retain species-specific counts, raw coverage and occlusion results.

## Proven completion gate

1. Requested spray is present and default roughness 0.45/emission strength 0.08 remain intact when the default material is used.
2. Small qualified spray features are not silently culled or replaced with foam.
3. Spray ownership and source stamps remain separate from surface and foam.

## Outputs

1. FSPT-158 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-158.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-158.review.md: independent review and finding dispositions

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

**Negative control:** Replace spray with foam material or omit small visible spray particles; the material/coverage fixtures must detect it.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
