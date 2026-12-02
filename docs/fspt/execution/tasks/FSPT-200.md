# FSPT-200 — Implement exactly-one-event Direct radiance

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Direct is frozen by non-null path length, including transmission, rather than a shortcut for explicit-light samples. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-165](FSPT-165.md), [FSPT-164](FSPT-164.md), [FSPT-198](FSPT-198.md), [FSPT-199](FSPT-199.md) |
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

1. Construct explicit analytic path classes ending on geometry/world after exactly one diffuse, reflective or BTDF event.
2. Accumulate all and only one-non-null-event radiance into Direct, independent of the sampling strategy used.
3. Ensure transparent null traversal does not increment the count and emitter/world contributions use the established weighting.
4. Verify equivalence across BSDF-only and MIS estimation means.

## Proven completion gate

1. Exactly one non-null scattering event defines Direct; one-refraction paths are included.
2. NEE implementation details do not change the semantic pass class.
3. Zero-event and >=2-event contributions do not leak into Direct.

## Outputs

1. FSPT-200 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-200.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-200.review.md: independent review and findings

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

**Negative control:** Classify Direct solely by use of NEE or increment the event count for null transparency; path-class controls must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
