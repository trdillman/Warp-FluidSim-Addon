# FSPT-164 — Align scattering-event caps and Russian roulette with the frozen path contract

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The current source's roulette start differs from the frozen event convention, and off-by-one caps bias all optical/pass results. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-155](FSPT-155.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. tests/render/test_fspt_sampling.py
3. tests/render/fixtures/fspt_acceptance_contract_v1.json
4. tests/render/test_fspt_acceptance_contract.py

## Work steps

1. Use the frozen definition of non-null scattering events to add path-length and roulette-boundary controls.
2. Align the product baseline to 12 total events including transmission, with transmission cap 12 and unbiased roulette only after event 5.
3. Retain progressive seed/sample identity and correct survival throughput compensation without any radiance clamp.
4. Run existing sampling controls and independent long-path energy cases; do not edit the frozen fixture to fit the implementation.

## Proven completion gate

1. Twelve reflection plus twelve transmission events is rejected; null transparency does not incorrectly consume a non-null event.
2. Roulette cannot occur before the permitted event boundary and its expected energy matches the non-roulette reference within reviewed uncertainty.
3. Seed 31/profile identity and no-hidden-clamp/adaptation rules remain unchanged.

## Outputs

1. FSPT-164 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-164.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-164.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/kernels.py
2. file:tests/render/test_fspt_acceptance_contract.py
3. file:tests/render/test_fspt_sampling.py
4. writer:fspt-integrator

**Negative control:** Enable roulette at the historical bounce>=3 point, drop survival compensation, or allow 24 total events; boundary/energy controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
