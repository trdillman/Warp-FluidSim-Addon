# FSPT-163 — Sample emissive geometry without changing its authored emission

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Emissive mesh sampling must preserve material evaluation, selection PDFs and visible-emission meaning. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-152](FSPT-152.md), [FSPT-155](FSPT-155.md), [FSPT-133](FSPT-133.md), [FSPT-064](FSPT-064.md) |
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
4. tests/render/test_fspt_sampling.py
5. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Identify required emissive triangles after evaluated material/texture assignment and preserve P1 direct-emission values.
2. Build the owned sampling data needed by the existing backend without conflating geometric and shading revisions.
3. Implement emitter selection and area-to-solid-angle handling with correct visibility and multiple-emitter probabilities.
4. Test constant/textured emitters, changing emission/geometry and emitter hits reached via reflection/refraction.

## Proven completion gate

1. Directly visible emission matches historical constant Emission; selected mesh-emitter probabilities normalize correctly.
2. Texture/material edits update illumination without stale sampling data.
3. Emitter-hit radiance and explicit-light estimates are not added twice.

## Outputs

1. FSPT-163 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-163.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-163.review.md: independent review and finding dispositions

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
7. writer:fspt-backend
8. writer:fspt-contracts
9. writer:fspt-integrator

**Negative control:** Omit emitter-selection probability or double-add a directly hit emitter; energy/reference controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
