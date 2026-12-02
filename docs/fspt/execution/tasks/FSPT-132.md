# FSPT-132 — Use evaluated shading normals separately from geometric boundary normals

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Correct evaluated normals span geometry domains and reflected/nonuniform transforms. |
| Phase / milestones | P4 / P2, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-127](FSPT-127.md), [FSPT-038](FSPT-038.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-038 from FSPT-038: shared owned corner/vertex normal/attribute layouts, material mapping, revisions and transforms
4. Accepted FSPT-064 from FSPT-064: stable asset/primitive/material query identity and exact aggregate-reference tie semantics

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. tests/render/test_fspt_sampling.py
3. tests/render/test_fspt_contracts.py
4. tests/acceptance/blender_fspt_edge_acceptance.py

## Work steps

1. Add flat/smooth/custom split-normal hit fixtures with seams, instances and reflected/nonuniform transforms under the shared core channel/query contracts.
2. Consume the core-owned normalized evaluated shading normals by stable primitive/corner correspondence; keep geometric orientation separately for boundary tests.
3. Apply interpolation/normalization at the hit without reapplying the core owner's world transform or changing the original sign for pass output.
4. Compare shading and boundary behavior against independent evaluated data; reuse FSPT-041 and FSPT-046 extraction/production results rather than implementing a second capture pipeline.

## Proven completion gate

1. Normal maximum angular error <=0.1 degrees; world positions <=1e-6 m absolute with zero relative tolerance where comparison applies.
2. Reflected transforms preserve declared winding/boundary orientation and material mapping exactly.
3. Smooth shading changes highlights without changing medium entry/exit orientation.

## Outputs

1. FSPT-132 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-132.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-132.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/kernels.py
2. file:tests/acceptance/blender_fspt_edge_acceptance.py
3. file:tests/render/test_fspt_contracts.py
4. file:tests/render/test_fspt_sampling.py
5. interface:asset-query-contract
6. interface:scene-channel-contract
7. writer:fspt-integrator

**Negative control:** Substitute geometric for custom shading normals, reapply the already-owned world transform or face-forward the exported normal; angular/orientation and shaded reference controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
