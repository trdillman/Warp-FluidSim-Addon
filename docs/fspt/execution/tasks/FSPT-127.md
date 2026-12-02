# FSPT-127 — Add owned immutable material and shading-input records

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This is a cross-module boundary change whose ownership and invalidation must be explicit. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-038](FSPT-038.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-038 from FSPT-038: shared owned corner/vertex normal/attribute layouts, material mapping, revisions and transforms

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/blender/fspt_scene.py
3. fluidSim_warp_blender51/fspt/backend.py
4. tests/render/test_fspt_contracts.py
5. tests/render/test_fspt_backend_boundary.py

## Work steps

1. Add failing controls for mutable texture/attribute/material backing data and missing radiance-changing revision inputs.
2. Extend the existing snapshot/result boundaries using the reviewed FSPT-126 fields; copy or retain qualified owners and validate type, size, finiteness and lifetime.
3. Include all shading-relevant inputs in radiance identity while preserving geometry reuse for pure shading edits.
4. Run focused contract/backend controls and retained P1 controls; review every existing caller before updating consumers.

## Proven completion gate

1. Mutating source Python/Blender data after capture cannot change the immutable renderer record.
2. A pure material/texture change invalidates radiance without forcing a geometry-key change; actual geometry/displacement changes retain geometry classification.
3. Malformed records fail before dispatch and historical constant materials still translate identically.

## Outputs

1. FSPT-127 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-127.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-127.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:tests/render/test_fspt_backend_boundary.py
5. file:tests/render/test_fspt_contracts.py
6. writer:appearance-scene
7. writer:fspt-backend
8. writer:fspt-contracts

**Negative control:** Mutate an original material/attribute buffer after capture and omit a texture revision from a candidate key; both controls must expose/reject the error.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
