# FSPT-131 — Resolve active graph outputs and linked scalar/vector values

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | A bounded graph traversal can be checked against explicit small graphs independently of native optics. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-127](FSPT-127.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. tests/render/test_fspt_material_translation.py

## Work steps

1. Add finite graph controls for active output selection, connected/unconnected nodes, scalar/vector/color socket conversion, invalid links and cycles.
2. Traverse only the evaluated active graph and lower typed constant/value links into the owned material record.
3. Respect mute/reroute behavior observed in FSPT-125; refuse a required unimplemented semantic with owner/node/socket path.
4. Run translation tests plus the existing constant-material controls.

## Proven completion gate

1. Disconnected unsupported nodes do not reject a valid graph; reachable unsupported nodes do.
2. Cycles/invalid links terminate with actionable diagnostics; no accidental graph truncation or generic-water substitution.
3. Scalar/vector/color conversions match the certified runtime's observed semantics for the frozen row set.

## Outputs

1. FSPT-131 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-131.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-131.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:tests/render/test_fspt_material_translation.py
3. writer:appearance-scene

**Negative control:** Connect a previously disconnected unsupported node to the active shader and require the same graph to change from accepted to explicit refusal.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
