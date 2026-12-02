# FSPT-124 — Bind the appearance gap inventory to the exact source

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OR — Open-weight, economical, low-to-medium reasoning; latency tolerant |
| Independent reviewer | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Why this model | Deterministic source inventory and historical-proof classification need a narrow, auditable read-only profile. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md) |
| Advisory effort | 20–40 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/blender/materials.py
5. tests/render/test_fspt_material_translation.py
6. tests/render/test_fspt_sampling.py
7. tests/render/test_fspt_camera.py
8. tests/render/fixtures/fspt_acceptance_contract_v1.json
9. tools/demos/check_demo_blends.py

## Work steps

1. Read the exact pinned source and enumerate supported material kinds, refused graph/camera features, owned channel records and current pass output.
2. Record the ten tracked demos, including nets_showcase, without changing any saved scene or confusing the frozen four-scene performance set with all demos.
3. Bind historical constant Diffuse/Emission/smooth Glass, constant Background and opaque Combined controls to their original evidence scope; identify only new gaps.
4. Cross-check inventory rows against the frozen compatibility/pass list and emit a finite source-gap table with exact existing owners.

## Proven completion gate

1. Every frozen required material, light, geometry, camera and pass item maps to an existing owner plus implemented/verified/open status.
2. P0/M0 remains complete; no P1 reimplementation or assertion that source-only reads establish native appearance.
3. The task names exactly ten demos; no optical fixture is added to demos/.

## Outputs

1. FSPT-124.source-coverage.json: finite gaps and current owners
2. FSPT-124.historical-proof-map.json: preserved bounded P1 records

## Evidence to submit

1. FSPT-124.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-124.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

None beyond the runbook.

**Negative control:** Delete one required item from an in-memory inventory copy and require the completeness check to reject it.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
