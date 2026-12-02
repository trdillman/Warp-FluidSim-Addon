# FSPT-203 — Implement premultiplied Combined and prove the additive identity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Combined must join ten-pass buffers and coverage without hiding incorrect decomposition. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-194](FSPT-194.md), [FSPT-195](FSPT-195.md), [FSPT-196](FSPT-196.md), [FSPT-197](FSPT-197.md), [FSPT-198](FSPT-198.md), [FSPT-199](FSPT-199.md), [FSPT-200](FSPT-200.md), [FSPT-201](FSPT-201.md), [FSPT-202](FSPT-202.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. fluidSim_warp_blender51/fspt/backend.py
4. fluidSim_warp_blender51/blender/fspt_engine.py
5. PROPOSED:tests/render/test_fspt_pass_semantics.py
6. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py

## Work steps

1. Integrate all ten owned pass buffers with the supported Blender result path and submitted image/source identity.
2. Produce scene-linear premultiplied RGBA Combined under the approved film/coverage convention.
3. Assert Combined.rgb = Emission+Environment+Direct+Indirect before display transform within the reviewed computed floating-point bound.
4. Exercise mixed emissive/reflective/refractive scenes, transparent backgrounds, zero alpha and pass-enable combinations.
5. Run existing historical opaque Combined still and final failure/retirement controls.

## Proven completion gate

1. Exactly ten required meanings are available; channel sizes/types match the reviewed mapping and no pass uses stale source identity.
2. The additive identity holds before display transform and Transmission is excluded from the sum.
3. Combined radiance is finite/nonnegative, alpha follows coverage and no forced opaque alpha remains.
4. Pass buffers and backend resources remain owned through complete readback/result publication.

## Outputs

1. FSPT-203 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-203.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-203.review.md: independent review and findings

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_fspt_export_acceptance.py
6. file:tests/render/test_fspt_pass_semantics.py
7. writer:fspt-backend
8. writer:fspt-contracts
9. writer:fspt-engine
10. writer:fspt-integrator

**Negative control:** Supply one stale pass buffer, omit an additive component, include Transmission twice or leave alpha hardcoded to one; semantic/native registration controls must fail.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
