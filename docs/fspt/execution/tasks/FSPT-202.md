# FSPT-202 — Implement Transmission as a refractive subset diagnostic

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This overlapping diagnostic is easy to double-count or confuse with transparency/coverage. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-170](FSPT-170.md), [FSPT-200](FSPT-200.md), [FSPT-201](FSPT-201.md) |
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

1. Track whether a path includes at least one true refraction/BTDF event separately from null transparency and reflection.
2. Accumulate those Direct/Indirect contributions into the Transmission diagnostic without removing them from their additive class.
3. Test direct/indirect BTDF paths, total reflection, pure transparent cutouts and nested media.
4. Verify nonnegative contribution membership and unchanged Combined when the diagnostic is enabled.

## Proven completion gate

1. Transmission is exactly the BTDF-containing subset of Direct+Indirect.
2. Pure reflection and transparent-null coverage do not falsely set the refraction marker.
3. Transmission is never an extra additive term in Combined and enabling the pass does not change sampling/energy.

## Outputs

1. FSPT-202 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-202.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-202.review.md: independent review and findings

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

**Negative control:** Add Transmission a second time into Combined or mark null cutout as BTDF; pass-membership/additivity controls must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
