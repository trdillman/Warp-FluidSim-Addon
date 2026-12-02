# FSPT-159 — Render bubbles with their owned channel and selected material

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bubbles interact with liquid interiors and must preserve both channel identity and intended material semantics. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-154](FSPT-154.md), [FSPT-153](FSPT-153.md), [FSPT-147](FSPT-147.md) |
| Advisory effort | 60–120 |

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

1. Bind bubble geometry/material/visibility from the inventory; distinguish default typed whitewater bubbles from an explicitly authored air-cavity dielectric fixture.
2. Render the selected bubble material without silently converting every bubble to a different physical model.
3. Add submerged, near-surface, isolated and empty-channel controls; retain nested-medium qualification as a separate dependency for air cavities.
4. Record bubble counts, owner/source stamps and measured coverage.

## Proven completion gate

1. The selected default preserves roughness 0.25 and emission strength 0.01 where used; authored cavity media retain their separate declared semantics.
2. Requested bubbles are visible and correctly occluded, with no silent species or material substitution.
3. Channel ownership/generation remains independent.

## Outputs

1. FSPT-159 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-159.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-159.review.md: independent review and finding dispositions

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

**Negative control:** Swap bubble and spray payloads or replace selected bubble material with generic air; species/material controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
