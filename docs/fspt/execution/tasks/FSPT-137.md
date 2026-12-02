# FSPT-137 — Evaluate UV and mapping coordinates from owned evaluated data

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Texture coordinates cross evaluated geometry, corner domains and material evaluation. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-127](FSPT-127.md), [FSPT-131](FSPT-131.md), [FSPT-038](FSPT-038.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-038 from FSPT-038: shared owned corner/vertex normal/attribute layouts, material mapping, revisions and transforms
4. Accepted FSPT-064 from FSPT-064: stable asset/primitive/material query identity and exact aggregate-reference tie semantics

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_contracts.py
5. tests/render/test_fspt_material_translation.py

## Work steps

1. Add evaluated-corner UV and coordinate-source fixtures with seams, instances and nonuniform/reflected transforms.
2. Consume the core-owned evaluated coordinate/domain arrays through FSPT-038 and implement the required material mapping operations; request any missing required UV/coordinate layer from the existing core capture owner instead of duplicating extraction.
3. Use barycentric interpolation at hits without merging distinct UV seam corners.
4. Verify world/object/generated/UV sources actually required by FSPT-126 and record route fallback for unsupported coordinate semantics.

## Proven completion gate

1. UV seams remain distinct and equivalent evaluated/GPU inputs agree within attribute relative error 1e-5 with absolute floor 1e-6.
2. Transforms apply once; index/material mapping is exact after declared correspondence.
3. Coordinate edits invalidate affected shading/geometry records appropriately.

## Outputs

1. FSPT-137 reviewed change and bounded outcome receipt
2. FSPT-137.coordinate-consumer-contract.json: capture-provider fields and material evaluation responsibilities

## Evidence to submit

1. FSPT-137.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-137.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_contracts.py
5. file:tests/render/test_fspt_material_translation.py
6. writer:appearance-scene
7. writer:fspt-contracts
8. writer:fspt-integrator

**Negative control:** Collapse two UV corners with one vertex index or apply an instance transform twice; the independent textured-seam fixture must reject it.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
