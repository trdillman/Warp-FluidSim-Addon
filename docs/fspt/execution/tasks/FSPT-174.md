# FSPT-174 — Implement the requested liquid volumetric scattering

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Volume transport, phase sampling and boundaries are a novel high-risk optical feature. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md), [FSPT-169](FSPT-169.md), [FSPT-165](FSPT-165.md) |
| Advisory effort | 120–240 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_material_translation.py
5. tests/render/test_fspt_sampling.py
6. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Bind the finite requested scattering/phase inputs and medium semantics from FSPT-126; do not invent unrequested volume features.
2. Create independent homogeneous-medium and zero-scattering limits with known optical depth/phase behavior.
3. Implement distance/event sampling, absorption coupling and required light visibility in the active medium.
4. Verify energy, phase normalization, null limits and transitions through nested liquid/glass boundaries.

## Proven completion gate

1. Requested scattering visibly and numerically contributes with the correct optical-depth dependence.
2. Zero scattering recovers the absorption-only result; sampled phase/PDF and energy normalization agree.
3. Native rough/opaque-liquid references remain required before compatibility closure.

## Outputs

1. FSPT-174 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-174.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-174.review.md: independent review and finding dispositions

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
5. file:tests/render/test_fspt_material_translation.py
6. file:tests/render/test_fspt_sampling.py
7. writer:appearance-scene
8. writer:fspt-integrator

**Negative control:** Ignore scattering while retaining accepted nodes or omit a free-flight/phase PDF factor; controlled volume references must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
