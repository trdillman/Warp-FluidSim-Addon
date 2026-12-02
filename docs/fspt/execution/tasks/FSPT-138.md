# FSPT-138 — Implement the opaque dielectric Principled base and rough reflection

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The Principled base/roughness lobe needs energy and sampling correctness, not just socket acceptance. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-127](FSPT-127.md), [FSPT-131](FSPT-131.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-064 from FSPT-064: stable asset/primitive/material query identity and exact aggregate-reference tie semantics

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/fspt/backend.py
5. tests/render/test_fspt_material_translation.py
6. tests/render/test_fspt_sampling.py

## Work steps

1. Add independent BRDF/lobe-weight controls for required Base Color, Roughness and dielectric reflection semantics from the certified build.
2. Translate those exact Principled inputs and implement their evaluation/sampling under the existing path contract.
3. Validate black/white, smooth/rough and grazing limits without changing the historical constant Diffuse path.
4. Retain raw linear outputs and per-input compatibility status pending native optical qualification.

## Proven completion gate

1. Required base/rough dielectric response has finite nonnegative radiance and energy-consistent independent controls.
2. Changing roughness changes the declared distribution; accepting the socket while rendering Lambert-only fails.
3. Historical constant Diffuse/Emission/smooth Glass controls remain passing.

## Outputs

1. FSPT-138 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-138.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-138.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_material_translation.py
6. file:tests/render/test_fspt_sampling.py
7. writer:appearance-scene
8. writer:fspt-backend
9. writer:fspt-contracts
10. writer:fspt-integrator

**Negative control:** Mutate the implementation to ignore roughness or omit the dielectric reflection lobe; independent reference fixtures must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
