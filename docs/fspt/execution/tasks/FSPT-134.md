# FSPT-134 — Evaluate material node groups with explicit boundary sockets

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Group expansion is a separable graph-identity problem once primitive value semantics are fixed. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-131](FSPT-131.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. tests/render/test_fspt_material_translation.py

## Work steps

1. Create nested group fixtures with linked and default interface inputs, repeated group instances and renamed display labels.
2. Lower the certified runtime's group interface semantics while preserving instance parameter bindings and graph identity.
3. Reject recursive or unsupported group contents with the complete group/node/socket path.
4. Compare expanded and equivalent flat graphs in host translation controls.

## Proven completion gate

1. Equivalent grouped and flat graphs yield equivalent owned expressions and material outputs.
2. Different values on two instances of one group remain independent; interface IDs are not confused with presentation names.
3. Changing a nested required input invalidates the shading identity.

## Outputs

1. FSPT-134 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-134.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-134.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:tests/render/test_fspt_material_translation.py
3. writer:appearance-scene

**Negative control:** Swap two same-named group-instance inputs or introduce a recursive reference; require mismatch/refusal rather than a shared cached value.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
