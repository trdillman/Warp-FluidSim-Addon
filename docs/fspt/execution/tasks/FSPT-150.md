# FSPT-150 — Close required scene visibility, modifiers and instance appearance semantics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This compatibility audit connects the evaluated reference with material/attribute content without redoing core transport. |
| Phase / milestones | P4 / P2, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-137](FSPT-137.md), [FSPT-132](FSPT-132.md), [FSPT-038](FSPT-038.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | 60–120 per independently bounded required scene family |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-038 from FSPT-038: shared owned corner/vertex normal/attribute layouts, material mapping, revisions and transforms
4. Accepted FSPT-064 from FSPT-064: stable asset/primitive/material query identity and exact aggregate-reference tie semantics

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. tests/render/test_fspt_material_translation.py
3. tests/acceptance/blender_fspt_edge_acceptance.py
4. fluidSim_warp_blender51/blender/fspt_device_scene.py

## Work steps

1. Enumerate the finite required object/collection instances, modifiers, generated surfaces, render/viewport visibility and overrides from FSPT-126.
2. Add or adapt one focused fixture per observed semantic, preserving the existing evaluated reference and declared GPU fallback.
3. Resolve only appearance/extraction gaps; use core-owner parity outputs for GPU routing and never skip a required modifier.
4. Verify material-slot/attribute/normal correspondence across copies and hidden/visible transitions.

## Proven completion gate

1. Every required scene row has exact declared semantics or an explicit unresolved decision; no anonymous geometry/override is silently ignored.
2. Positions meet 1e-6 m absolute, normals <=0.1 degrees, attributes <=1e-5 relative with 1e-6 floor; topology/material correspondence is exact.
3. GPU ineligibility selects the evaluated fallback visibly; this card does not requalify acceleration/lifetime.

## Outputs

1. FSPT-150 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-150.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-150.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:tests/acceptance/blender_fspt_edge_acceptance.py
4. file:tests/render/test_fspt_material_translation.py
5. writer:appearance-scene
6. writer:device-scene

**Negative control:** Hide one required instance or drop a modifier/slot override while keeping counts constant; the semantic fixture must detect the omission.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
