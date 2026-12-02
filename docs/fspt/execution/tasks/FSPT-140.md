# FSPT-140 — Implement point-light illumination and finite emitter size

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Point/finite-radius light sampling needs correct attenuation and singular-limit handling. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-133](FSPT-133.md) |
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

1. Create analytic inverse-square and certified finite-radius reference cases using the frozen light units.
2. Implement required point-light sampling, visibility and finite-size semantics.
3. Check distance, radius, transform and energy edits and link sampled PDFs to the planned MIS contract.
4. Run dark/occluded/visible and small-radius controls without clamping energy.

## Proven completion gate

1. Required point-light attenuation, total energy and size response match the independent reference.
2. No nonfinite radiance occurs at tested boundary cases and source units remain explicit.
3. The constant-emission/world P1 subset stays unchanged.

## Outputs

1. FSPT-140 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-140.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-140.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/acceptance/blender_fspt_optical_acceptance.py
5. file:tests/render/test_fspt_sampling.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Use inverse-distance attenuation or ignore light radius; analytic/reference controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
