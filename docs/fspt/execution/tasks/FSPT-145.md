# FSPT-145 — Resolve fluidsim_viscosity and mapped liquid roughness

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | The authoritative scalar attribute and MapRange are a bounded default-material requirement. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-135](FSPT-135.md), [FSPT-127](FSPT-127.md) |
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

## Work steps

1. Bind the actual evaluated fluidsim_viscosity domain and certified missing-attribute behavior.
2. Evaluate Attribute Fac through the generator's clamped 0..2 to 0.02..0.4 mapping.
3. Carry interpolated roughness and its revision into the material evaluation without editing solver viscosity.
4. Test lower/upper/out-of-range/missing and animated viscosity values.

## Proven completion gate

1. Per-hit roughness follows the frozen generator mapping; no global constant roughness replaces varying data.
2. Required scalar values agree at relative error <=1e-5 with absolute floor 1e-6.
3. Renderer reads never mutate simulation viscosity or settings.

## Outputs

1. FSPT-145 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-145.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-145.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_material_translation.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Replace the attribute with its mesh average; two-region viscosity fixtures must reject the flattened result.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
