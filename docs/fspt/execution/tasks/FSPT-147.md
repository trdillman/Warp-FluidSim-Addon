# FSPT-147 — Evaluate display_color for surface, particle and whitewater diagnostics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | This is a narrow named-attribute path with existing authoritative generators. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-127](FSPT-127.md), [FSPT-136](FSPT-136.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Core-owned evaluated/device attribute channels from FSPT-041 and FSPT-042 and FSPT-038; this task evaluates shader semantics rather than reimplementing producer interpolation/publication.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/blender/materials.py
3. fluidSim_warp_blender51/fspt/contracts.py
4. fluidSim_warp_blender51/fspt/kernels.py
5. tests/render/test_fspt_material_translation.py
6. tests/acceptance/blender_attribute_viz_acceptance.py

## Work steps

1. Record the evaluated display_color domains for the three default diagnostic material kinds.
2. Evaluate display_color through the existing material graphs while preserving each owner channel.
3. Create distinct per-element values and an absent-attribute control for every required diagnostic output.
4. Verify translation and attribute values without changing output-publication or UI policy.

## Proven completion gate

1. Each requested diagnostic channel displays its own evaluated values and material assignment.
2. Attribute comparison meets relative error <=1e-5 with absolute floor 1e-6.
3. Enabling a diagnostic does not manufacture a new surface generation or omit another required visible channel.

## Outputs

1. FSPT-147 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-147.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-147.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_attribute_viz_acceptance.py
6. file:tests/render/test_fspt_material_translation.py
7. writer:appearance-scene
8. writer:fspt-integrator

**Negative control:** Swap particle and whitewater display_color sources; per-channel marker colors must expose the error.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
