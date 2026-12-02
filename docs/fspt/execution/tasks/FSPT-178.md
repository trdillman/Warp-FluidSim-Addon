# FSPT-178 — Prove Snell directions and total-internal-reflection leakage

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Refraction and TIR share a boundary decision but have distinct mandatory directional/energy assertions. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md), [FSPT-170](FSPT-170.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 60–120 plus measured tracing time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Existing owned certified native runner, private profile/extensions and storage hooks
4. FSPT-129 reference/mask/statistical adapters; immutable fixture recipe and independent seed groups

## Files / inspected seams

1. tests/render/test_fspt_sampling.py
2. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
3. tools/gate/fspt_contract.py

## Work steps

1. Build analytic entering/exiting angle cases and above-critical rays for water and glass, including critical-angle neighborhoods.
2. Measure actual native transmitted directions and at least 1,048,576 stochastic leakage trials with retained independent seeds.
3. Compare angular error to Snell's law and transmitted-energy leakage to unit incident energy.
4. Use exact-binomial 99% leakage bounds and retain zero-observation uncertainty rather than reporting zero error.

## Proven completion gate

1. Snell transmitted-direction angular error <=0.25 degrees.
2. TIR leakage estimate+uncertainty <=0.0001; 99% half-width <=0.000025 and stochastic rays >=1,048,576.
3. No transmitted ray is invented above critical angle; nested medium IORs come from the qualified state.

## Outputs

1. FSPT-178.snell-directions.json
2. FSPT-178.tir-leakage-confidence.json

## Evidence to submit

1. Per-task fixture/generator/material/camera/light/mask SHA256 manifest
2. Per-task original Cycles converging pair, raw linear FSPT arrays/EXR and unedited screenshots
3. Per-task reference/candidate/control metrics with 99% intervals and terminal native/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. writer:appearance-fixtures

**Negative control:** Force a tiny transmission probability above the critical angle or perturb refracted direction by >0.25 degrees; the controls must fail.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
