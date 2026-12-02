# FSPT-170 — Implement rough dielectric transmission and its smooth limit

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Microfacet transmission has coupled eta, Jacobian, PDF and boundary requirements. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-153](FSPT-153.md), [FSPT-155](FSPT-155.md), [FSPT-166](FSPT-166.md), [FSPT-165](FSPT-165.md) |
| Advisory effort | 120–240 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. tests/render/test_fspt_sampling.py
4. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Freeze the required rough Glass/Principled distribution semantics from the certified input inventory.
2. Add independent reflection/transmission normalization, reciprocity/transport and grazing/critical-angle controls.
3. Implement rough BSDF evaluation and sampling with matching PDFs and the radiance eta correction.
4. Check roughness→0 convergence to the preserved smooth Glass path and interaction with nested media/absorption.

## Proven completion gate

1. Smooth-limit Fresnel/Snell/TIR controls remain within frozen bounds and rough-energy/reference comparisons pass.
2. Reflection/transmission choice and PDF weights preserve expected energy without clipping or hidden bounce removal.
3. Roughness from fluidsim_viscosity materially changes transmission and highlights.

## Outputs

1. FSPT-170 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-170.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-170.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/contracts.py
2. file:fluidSim_warp_blender51/fspt/kernels.py
3. file:tests/acceptance/blender_fspt_optical_acceptance.py
4. file:tests/render/test_fspt_sampling.py
5. writer:fspt-contracts
6. writer:fspt-integrator

**Negative control:** Remove the transmission Jacobian/eta correction or treat rough transmission as smooth refraction plus blur; independent controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
