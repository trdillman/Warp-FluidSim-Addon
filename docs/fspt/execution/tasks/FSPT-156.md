# FSPT-156 — Evaluate required normal maps and bump perturbations

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Shading-normal perturbation must preserve boundary side, energy and texture-space meaning. |
| Phase / milestones | P4 / P2, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-137](FSPT-137.md), [FSPT-152](FSPT-152.md), [FSPT-132](FSPT-132.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_material_translation.py
5. tests/render/test_fspt_sampling.py

## Work steps

1. Bind required normal-map spaces, tangent conventions, bump scale/strength and linked inputs from the native inventory.
2. Build independent oriented plane/curved-surface perturbation fixtures with mirrored UVs and reflected transforms.
3. Implement the required shading-normal evaluation while using geometric normals for medium boundaries and robust ray offsets.
4. Validate disabled/flat limits and native reference response before claiming normal/bump support.

## Proven completion gate

1. Flat/zero-strength input recovers evaluated shading normals and reflected/mirrored cases retain the correct orientation.
2. Perturbations do not reverse medium entry/exit or introduce nonfinite radiance.
3. Each inventoried normal/bump mode has a matched reference and explicit unresolved-mode diagnostic.

## Outputs

1. FSPT-156 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-156.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-156.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_material_translation.py
5. file:tests/render/test_fspt_sampling.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Use sRGB conversion for a normal data map or use a bumped normal as the medium boundary normal; the orientation/optical controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
