# FSPT-197 — Implement first-hit linear Albedo with textures and attributes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The pass must evaluate the real material graph before lighting, which has a finite independent reference. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-152](FSPT-152.md), [FSPT-144](FSPT-144.md), [FSPT-145](FSPT-145.md), [FSPT-147](FSPT-147.md), [FSPT-155](FSPT-155.md), [FSPT-149](FSPT-149.md) |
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

1. Create material/texture/attribute fixtures with independently known linear base/scattering colors and varying illumination.
2. Output first-hit evaluated base/scattering color under the approved mixed-material/sample reduction policy.
3. Emit (0,0,0) for no hit and preserve color/data interpretation without illumination or display transform.
4. Compare output before/after light changes and attribute/image edits.

## Proven completion gate

1. Albedo is unchanged by pure lighting changes and changes with actual required texture/attribute/material input.
2. No hit is zero and scene-linear values follow the approved material meaning.
3. Required attribute data match relative error <=1e-5 with absolute floor 1e-6; no generic fluid tint is substituted.

## Outputs

1. FSPT-197 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-197.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-197.review.md: independent review and findings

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

**Negative control:** Bake light intensity into Albedo or ignore fluidsim_color/texture variation; independent linear values must reject it.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
