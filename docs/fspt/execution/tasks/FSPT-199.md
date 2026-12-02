# FSPT-199 — Implement zero-scatter primary-ray Environment

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | World-radiance separation is narrow once event counting and transparent-film policy are fixed. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-160](FSPT-160.md), [FSPT-164](FSPT-164.md), [FSPT-194](FSPT-194.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. PROPOSED:tests/render/test_fspt_pass_semantics.py
4. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py

## Work steps

1. Create constant/HDR rotated-world fixtures for direct visibility, reflected world and refracted world.
2. Accumulate direct primary-ray world radiance only into Environment under the approved film/null-path representation.
3. Keep scattered world paths in Direct/Indirect and preserve selected transparent/opaque film semantics.
4. Verify background color/rotation edits and no-world black output.

## Proven completion gate

1. Environment contains only zero-scatter primary-ray world radiance with no extra display transform.
2. Reflected or refracted world paths are not classified as zero-scatter Environment.
3. Environment/Combined/Alpha relation satisfies the approved transparent-film representation without double counting.

## Outputs

1. FSPT-199 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-199.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-199.review.md: independent review and findings

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/contracts.py
2. file:fluidSim_warp_blender51/fspt/kernels.py
3. file:tests/acceptance/blender_fspt_export_acceptance.py
4. file:tests/render/test_fspt_pass_semantics.py
5. writer:fspt-integrator
6. writer:fspt-pass-contract

**Negative control:** Classify all world misses as Environment or bake the view transform into it; independent path/value controls must fail.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
