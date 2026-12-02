# FSPT-154 — Capture required visible particles as owned render primitives

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Point geometry requires a concrete identity/radius/material/lifetime contract distinct from surface publication. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-127](FSPT-127.md), [FSPT-144](FSPT-144.md), [FSPT-147](FSPT-147.md), [FSPT-038](FSPT-038.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Accepted FSPT-038 from FSPT-038: shared owned corner/vertex normal/attribute layouts, material mapping, revisions and transforms
4. Accepted FSPT-064 from FSPT-064: stable asset/primitive/material query identity and exact aggregate-reference tie semantics

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/blender/output_publication.py
5. tests/render/test_fspt_contracts.py
6. tests/acceptance/blender_gpu_particle_preview_acceptance.py

## Work steps

1. Bind the required particle representation, radius/size, attributes, transform and visibility from the native inventory.
2. Choose the existing qualified geometry conversion or reviewed renderer primitive within the fixed architecture; preserve PublishedPoints ownership and source stamps.
3. Carry immutable owned point data/materials and render first-hit coverage without treating a point update as a surface generation.
4. Add empty/nonempty, size, attribute and owner-transition controls.

## Proven completion gate

1. Requested particles are visible with the correct source, per-point size/color and material; no silent omission.
2. Owner/channel generations remain independent and renderer reads cannot mutate or step the solver.
3. Unknown radius/representation semantics stay blocked rather than being invented.

## Outputs

1. FSPT-154 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-154.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-154.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/output_publication.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_gpu_particle_preview_acceptance.py
6. file:tests/render/test_fspt_contracts.py
7. owner:output-publication-interface
8. writer:appearance-scene
9. writer:fspt-contracts
10. writer:fspt-integrator

**Negative control:** Advance only particle publication while freezing the surface, then suppress particle primitives; identity and visibility controls must independently reject false success.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
