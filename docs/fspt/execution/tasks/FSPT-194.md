# FSPT-194 — Implement camera coverage Alpha, cutouts and film transparency

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Coverage must remain independent of glass transmission and correct through antialiasing/null events. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-193](FSPT-193.md), [FSPT-155](FSPT-155.md), [FSPT-139](FSPT-139.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/blender/fspt_engine.py
5. PROPOSED:tests/render/test_fspt_pass_semantics.py
6. tests/acceptance/blender_fspt_edge_acceptance.py

## Work steps

1. Create independent opaque/transparent-film, glass, cutout/material-alpha and analytic antialiased-edge fixtures.
2. Implement coverage accumulation under the approved sample-reduction policy, keeping glass geometric coverage and null-cutout semantics separate from transmitted radiance.
3. Remove only the superseded transparent-film refusal; preserve remaining unsupported final-output guards.
4. Test coverage zero/one/intermediate cases, background and multiple transparent layers without assuming viewport diffuse_color alpha equals shader alpha.

## Proven completion gate

1. Alpha is camera coverage in [0,1]; glass keeps geometric coverage.
2. No-hit background Alpha is 0 for transparent film and 1 for opaque film.
3. Material alpha/cutouts and AA match independent known coverage; shading/refraction energy is not reused as coverage.
4. Unresolved required alpha semantics still cause explicit Final refusal.

## Outputs

1. FSPT-194 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-194.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-194.review.md: independent review and findings

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_fspt_edge_acceptance.py
6. file:tests/render/test_fspt_pass_semantics.py
7. writer:appearance-scene
8. writer:fspt-contracts
9. writer:fspt-engine
10. writer:fspt-integrator

**Negative control:** Set glass alpha to transmitted energy, ignore cutout, or infer node alpha from display color; independent coverage controls must fail.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
