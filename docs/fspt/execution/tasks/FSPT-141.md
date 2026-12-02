# FSPT-141 — Implement sun-light direction, energy and angular extent

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Directional illumination and finite angular size require independent radiometric controls. |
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

1. Bind sun intensity/angular-size semantics from the certified runtime and independent irradiance cases.
2. Implement required direction, transform and angular sampling under the owned light contract.
3. Verify distance independence and soft/hard shadow limits without treating sun as a distant point source with arbitrary scale.
4. Run energy and transform controls plus historical constant-world tests.

## Proven completion gate

1. Sun energy is independent of scene translation/distance and its direction follows the evaluated transform.
2. Angular-size response and shadow boundary match the independent reference.
3. No undeclared light intensity normalization or radiance clamp is introduced.

## Outputs

1. FSPT-141 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-141.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-141.review.md: independent review and finding dispositions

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

**Negative control:** Move the scene without changing orientation or perturb the direction sign; distance/direction controls must detect the incorrect response.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
