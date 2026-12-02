# FSPT-125 — Inventory saved scene graphs in the certified Blender runtime

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Observed Blender sockets, evaluated attributes and visible species cannot be inferred safely from source generators. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-124](FSPT-124.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-124 source-gap table
4. Current owned native lease/profile invocation from FSPT-005

## Files / inspected seams

1. tests/acceptance/blender_fspt_acceptance.py
2. fluidSim_warp_blender51/blender/materials.py
3. tools/demos/check_demo_blends.py
4. fluidSim_warp_blender51/blender/fspt_scene.py

## Work steps

1. Use the existing owned native runner with certified Blender, private absolute extensions/profile and mandatory storage hooks; reopen disposable copies of all ten tracked demos. Include any already nominated representative production-scene fixtures; missing required representative assets remain explicit inventory blockers rather than an assumed universal ten-demo coverage claim.
2. Record actual active material/world outputs, socket identifiers/defaults/links, groups/procedurals, image paths/colorspaces, light types/units, camera settings and visible FluidSim channels. Also retain observation-backed supported RenderEngine pass-registration/channel capabilities and available independent reader/version details for FSPT-193; any unavailable capability stays explicit.
3. Capture evaluated attribute domains, normal layers, required modifier/instance/visibility semantics and required point/whitewater species without advancing from renderer callbacks.
4. Hash the finite native inventory and scene copies; retain loaded-source/runtime identities, command, terminal result and unresolved inspection failures.

## Proven completion gate

1. All ten scene hashes and names appear; every observed required graph edge and visible output has an inventory row.
2. Unknown nodes, missing assets and runtime refusal remain explicit OPEN/BLOCKED rows rather than disappearing.
3. Native output is an inventory receipt, not a claim that FSPT rendered the content.

## Outputs

1. FSPT-125.native-scene-inventory.json
2. FSPT-125.scene-and-assets.sha256
3. FSPT-125.native-terminal.json
4. FSPT-125.pass-api-and-reader-capability.json

## Evidence to submit

1. FSPT-125.native-scene-inventory.json: observed sockets, channels, source paths and hashes
2. FSPT-125.native-terminal.json: full command, runtime/GPU identity, lease and terminal status

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. writer:appearance-fixtures

**Negative control:** Include a disposable graph with one linked unsupported node and one requested visible species; both must appear as unresolved requirements.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
