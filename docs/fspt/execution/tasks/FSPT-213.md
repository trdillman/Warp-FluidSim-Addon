# FSPT-213 — Evaluate one reconstruction hypothesis with raw/history-disabled controls

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Optional denoising/reuse must earn a separately named profile and survive refractive/topology temporal gates. |
| Phase / milestones | P4 optional research / P4 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-129](FSPT-129.md), [FSPT-184](FSPT-184.md) |
| Advisory effort | 120–240 bounded experiment |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (authorization):** Only when raw baseline measurements justify one bounded reconstruction experiment and the lead authorizes its separate profile study; never block the required baseline.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Immutable raw/history-disabled temporal and native-1080p baseline results
4. Retained terminal FSPT-186 and FSPT-187/059 raw baseline measurements, which may be FAILED; no passing-profile precondition is manufactured

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. fluidSim_warp_blender51/fspt/viewport.py
3. fluidSim_warp_blender51/fspt/contracts.py
4. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
5. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Choose one measured spatial-denoising or temporal-reuse hypothesis and define guide/invalidating-history semantics before experimentation.
2. Keep raw and history-disabled output, exact profile identity and matched native-resolution quality/cost fixtures.
3. Evaluate thin-feature precision/recall, refracted-background/disocclusion residual, camera cuts, remeshing, memory and end-to-end age; native work uses existing exclusive admission.
4. Present a concrete accept/reject proposal for a separate immutable reconstruction profile; do not change baseline profiles or offer unqualified motion vectors.

## Proven completion gate

1. Raw frozen profiles remain unchanged; optional reconstruction never inherits their pass.
2. Thin precision/recall lower bounds >=0.95 and excess ghost residual <=0.02 after two new frames apply alongside all applicable quality/freshness gates.
3. Primary-surface guides are not assumed valid for refracted backgrounds or changing topology.
4. Any motion-vector/reconstruction convention is frozen and separately qualified before exposure.

## Outputs

1. FSPT-213.reconstruction-research-decision.md

## Evidence to submit

1. FSPT-213 paired raw/history-disabled/reconstructed images and temporal residual/cost/memory records if admitted
2. FSPT-213.reconstruction-research-decision.md: independent review, separate profile proposal and adopt/reject rationale

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#rendering-algorithms-and-optimization-order
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6
3. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export.motion_vectors

## Shared resource locks

1. research:isolated-reconstruction-branch
2. writer:fspt-integrator
3. writer:fspt-viewport

**Negative control:** Feed only primary-surface motion through refracted-background disocclusion or preserve history across a camera cut; temporal controls must reject.

**If the gate fails:** Retain the baseline/raw result and reject unqualified reconstruction. Do not relax masks/tolerances, borrow baseline pass status or silently enable history/upscaling.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
