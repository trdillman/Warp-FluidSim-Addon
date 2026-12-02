# FSPT-155 — Implement required shader mixtures with correct weights and event semantics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Mixed closures must preserve PDFs, energy and pass-event classification. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-138](FSPT-138.md), [FSPT-148](FSPT-148.md), [FSPT-153](FSPT-153.md), [FSPT-136](FSPT-136.md) |
| Advisory effort | 90–180 |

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

## Work steps

1. Freeze the required Mix/Add Shader cases and their certified semantics from FSPT-126.
2. Add independent zero/one/intermediate mix controls and shared-input graph fixtures.
3. Implement closure evaluation and sampling with matched weights/PDFs and explicit non-null versus transparent events.
4. Retain per-closure transmission/emission markers needed by frozen passes and run energy controls.

## Proven completion gate

1. Zero/one endpoints match their original closure exactly and intermediate response matches independent mixture expectation.
2. No emission or transmission contribution is counted twice and null events do not increment non-null scattering count.
3. Unsupported mixed content remains an explicit failure.

## Outputs

1. FSPT-155 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-155.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-155.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_material_translation.py
5. file:tests/render/test_fspt_sampling.py
6. writer:appearance-scene
7. writer:fspt-integrator

**Negative control:** Select a closure with one probability while weighting it with another, or count a transparent null event as scattering; the control must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
