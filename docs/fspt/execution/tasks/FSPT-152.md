# FSPT-152 — Apply image colorspaces exactly once during texture ingestion

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Color/data interpretation is easy to make visually plausible but numerically wrong. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-143](FSPT-143.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_material_translation.py
5. tests/acceptance/blender_fspt_acceptance.py

## Work steps

1. Create color and data textures with independently known linear values under each required inventoried colorspace.
2. Use the certified Blender color configuration for color textures and preserve Non-Color/data values without transfer functions.
3. Record image input colorspace and configuration in the snapshot/evidence and handle alpha according to observed image semantics.
4. Compare shader-input values before lighting and retain an HDR emission texture control.

## Proven completion gate

1. Color texture values match the independent linear conversion; data/normal/roughness textures are not gamma transformed.
2. A colorspace edit invalidates shading; the conversion is not reapplied during tracing or export.
3. HDR texture radiance remains unclamped.

## Outputs

1. FSPT-152 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-152.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-152.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/acceptance/blender_fspt_acceptance.py
5. file:tests/render/test_fspt_material_translation.py
6. writer:appearance-scene
7. writer:fspt-backend
8. writer:fspt-integrator

**Negative control:** Apply the transfer curve twice or tag a roughness data texture as sRGB in the mutation control; numeric input comparisons must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
