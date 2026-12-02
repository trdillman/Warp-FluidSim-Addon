# FSPT-195 — Implement first-hit metric Depth and no-hit infinity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A calibrated open-weight model can implement this narrowly frozen value/pass mapping from explicit fixtures; independent frontier review and the required native gates own correctness closure. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-128](FSPT-128.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Dispatch only after the selected open-weight profile passes the project's calibration for this exact narrow task class; otherwise reassign to MB without changing evidence requirements.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. PROPOSED:tests/render/test_fspt_pass_semantics.py
4. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py

## Work steps

1. Create known-distance perspective/orthographic surfaces and oblique normalized-primary-ray cases under the approved ray-origin/reduction policy.
2. Write first camera-visible surface distance in meters into the owned Depth result.
3. Emit positive infinity for no hit and preserve it through the native pass/file path without treating it as invalid radiance.
4. Check unit scale, clipping, transparency/cutout and first-hit selection.

## Proven completion gate

1. Depth matches independent primary-ray distances in meters within the reviewed arithmetic/encoding bound.
2. No hit is positive infinity, never zero or a finite far clip.
3. Glass/cutout visibility follows the frozen camera-visible surface policy and Depth does not become post-refraction path length.

## Outputs

1. FSPT-195 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-195.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-195.review.md: independent review and findings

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

**Negative control:** Store camera-Z instead of ray distance, retain raw nonnormalized t, or serialize no-hit as zero; analytic cases must fail.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
