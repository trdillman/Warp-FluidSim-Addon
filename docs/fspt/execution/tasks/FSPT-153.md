# FSPT-153 — Translate Principled transmission weight and IOR into dielectric records

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This bounded translation bridge must preserve the authored material while later optical tasks qualify transport. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-138](FSPT-138.md), [FSPT-144](FSPT-144.md), [FSPT-145](FSPT-145.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. tests/render/test_fspt_material_translation.py
4. fluidSim_warp_blender51/blender/materials.py

## Work steps

1. Add socket controls for Transmission Weight, IOR, roughness, color and required alpha values, including exact defaults from FluidSim Liquid.
2. Lower the inputs to the reviewed dielectric/material record without reducing the graph to constant Glass.
3. Validate finite ranges and radiance identity for linked/animated parameters.
4. Retain explicit pending transport status until rough/nested optical tasks pass.

## Proven completion gate

1. The unchanged default FluidSim Liquid graph yields transmission 1, IOR 1.33, evaluated fluidsim_color and viscosity-driven roughness.
2. Host translation passes are labeled translation-only and do not close optical coverage.
3. Malformed parameters fail with node/socket context; no solver/default-material generator edits are required.

## Outputs

1. FSPT-153 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-153.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-153.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/blender/materials.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:tests/render/test_fspt_material_translation.py
5. writer:appearance-scene

**Negative control:** Replace the full default graph with a fixed smooth Glass or force IOR 1.45; exact record controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
