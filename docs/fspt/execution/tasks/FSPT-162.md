# FSPT-162 — Integrate whitewater aggregate and species visibility with liquid output

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Joint visibility must prove no required species disappears when channels are combined. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-157](FSPT-157.md), [FSPT-158](FSPT-158.md), [FSPT-159](FSPT-159.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/blender/materials.py
3. fluidSim_warp_blender51/blender/output_publication.py
4. tests/acceptance/blender_whitewater_truth_acceptance.py
5. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Capture the actual aggregate/typed-whitewater selection policy and selected materials from the certified scene inventory.
2. Add one joint surface/foam/spray/bubble/particle fixture whose species can each be identified independently.
3. Verify opacity/emission/mixing, output toggles, simultaneous publication and empty/error transitions through existing owners.
4. Retain per-species raw images/counts and compare each on/off difference without mutating solver output settings for a false pass.

## Proven completion gate

1. Every requested visible species contributes the expected pixels and selected material; no double rendering of aggregate plus typed copies.
2. Default aggregate whitewater roughness 0.6 and emission strength 0.05 remain intact where selected.
3. A failed required species blocks new scene acceptance; unrelated channels cannot certify it.

## Outputs

1. FSPT-162 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-162.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-162.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:fluidSim_warp_blender51/blender/output_publication.py
4. file:tests/acceptance/blender_fspt_optical_acceptance.py
5. file:tests/acceptance/blender_whitewater_truth_acceptance.py
6. owner:output-publication-interface
7. writer:appearance-fixtures
8. writer:appearance-scene

**Negative control:** Intentionally omit one species, duplicate aggregate plus typed points, and freeze one source while counters advance; all three controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
