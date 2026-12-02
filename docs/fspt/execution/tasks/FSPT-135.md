# FSPT-135 — Evaluate required scalar math and Map Range operations

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | A calibrated open-weight model can implement this narrowly frozen value/pass mapping from explicit fixtures; independent frontier review and the required native gates own correctness closure. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-131](FSPT-131.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Dispatch only after the selected open-weight profile passes the project's calibration for this exact narrow task class; otherwise reassign to MB without changing evidence requirements.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. tests/render/test_fspt_material_translation.py
3. fluidSim_warp_blender51/blender/materials.py

## Work steps

1. Select the exact scalar operations/MapRange modes from FSPT-126 and add independent boundary/interior value tables.
2. Implement socket conversion, clamping and degenerate-range behavior observed in certified Blender.
3. Bind operation modes and operands to radiance identity and report unsupported modes explicitly.
4. Run the default-material translation controls and each operation's negative case.

## Proven completion gate

1. The viscosity mapping 0..2 to 0.02..0.4 with clamp matches the authoritative material generator, including out-of-range input.
2. Every required operation row has expected-value evidence independent of the implementation.
3. No nonfinite graph value enters tracing without an actionable refusal.

## Outputs

1. FSPT-135 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-135.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-135.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:tests/render/test_fspt_material_translation.py
4. writer:appearance-scene

**Negative control:** Disable the MapRange clamp in a mutation control; an out-of-range viscosity fixture must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
