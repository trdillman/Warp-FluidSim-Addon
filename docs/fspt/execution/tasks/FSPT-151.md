# FSPT-151 — Implement spot-light cone and blend semantics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Spot shape and falloff are bounded but require correct sampling normalization. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-140](FSPT-140.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_sampling.py
5. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Freeze the required cone angle, blend, size, transform and intensity semantics from FSPT-125.
2. Implement spotlight evaluation and sampling with the correct angular support and normalization.
3. Test on-axis, blend-band, outside-cone and occluded points against independent references.
4. Bind animated cone/blend edits to radiance identity.

## Proven completion gate

1. Outside-cone contribution is zero within the analytic precision bound; the blend region follows certified semantics.
2. Integrated emitter energy and attenuation match the unit contract.
3. Cone edits affect new output without stale light state.

## Outputs

1. FSPT-151 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-151.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-151.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/acceptance/blender_fspt_optical_acceptance.py
5. file:tests/render/test_fspt_sampling.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Ignore the blend or sample outside the cone with nonzero weight; angular-support/reference tests must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
