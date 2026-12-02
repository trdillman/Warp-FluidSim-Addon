# FSPT-126 — Freeze the finite compatibility rows and appearance interfaces

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Scope and shading semantics affect every later task; unknown required inputs must not be silently excluded. |
| Phase / milestones | P4 / P4 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | [FSPT-125](FSPT-125.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Published discovered-family-templates.json: original FSPT-146 procedural and FSPT-149 extra-Principled implementation templates; allocate new stable FSPT IDs, never reuse their original keys.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/blender/fspt_scene.py
3. fluidSim_warp_blender51/blender/materials.py
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md

## Work steps

1. Join frozen contract requirements with the source/native inventories; give each required socket, procedural family, world feature, channel and engine-specific setting a stable row ID.
2. Assign exact semantics and independent fixture/reference to each row; record artist-selected approximations only when an existing explicit choice is documented.
3. Specify the material expression/attribute/light/media data needed across existing owners, without inventing deployed API signatures or changing solver/publication ownership.
4. For each actually discovered unverified required procedural or extra-Principled family, append one new stable required FSPT implementation task using the corresponding preserved per-family template, binding its exact family, modes, fixtures, inputs and controls; split independently rejectable algorithms into separate new tasks.
5. While FSPT-146 and FSPT-149 remain PLANNED, append their new child task IDs to the existing dependencies and bind an explicit expansion receipt; obtain independent plan review before clearing expansion_required. If a family inventory is empty, bind the native inventory proof and a separately reviewed no-child receipt instead.
6. Escalate any necessary material policy or ownership change as a concrete reviewed decision; keep required rows blocked until that decision, without reducing the contract.

## Proven completion gate

1. Every required row has an implementation task, verifier, finite input set and individual closure criterion.
2. No unknown required node is marked optional, supported or done merely because FSPT currently refuses it.
3. The record preserves existing P1 semantics, stable source IDs and rendering-without-solver-stepping.
4. Any required representative production scene/input not yet supplied stays an explicit unresolved row; ten demos do not imply universal Cycles/Eevee compatibility.
5. Every actually discovered unverified procedural or extra-Principled family has one newly appended stable required FSPT task with finite named semantics and its own implementation, proof and independent review; one task ID is never reused for multiple families.
6. Only PLANNED FSPT-146 and FSPT-149 coverage parents have their dependencies/expansion receipt updated; all previous dependencies and all published IDs/definitions remain preserved except the explicitly reviewed expansion metadata. expansion_required stays true until independent plan review accepts the complete mapping, after which accepted child dependencies still gate parent claims.
7. An empty inventory requires actual native-inventory proof plus an explicit independently reviewed no-child receipt. Missing, unknown or uninspected families cannot be interpreted as an empty set or assumed complete.

## Outputs

1. FSPT-126.compatibility-contract.json: required row IDs, semantics, owners and task expansion
2. FSPT-126.interface-review.md
3. FSPT-126.family-expansion-receipt.json: native inventory hash, each family-to-new-FSPT-ID mapping, preserved parent dependency sets and exact child definition hashes
4. FSPT-126.family-expansion-review.md: independent plan review and explicit no-child decisions where applicable

## Evidence to submit

1. FSPT-126.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-126.review.md: independent review and finding dispositions
3. FSPT-126.family-expansion-receipt.json: complete finite native family inventory and new stable child IDs/definition hashes
4. FSPT-126.family-expansion-review.md: independent expansion/no-child acceptance and preserved parent dependency audit

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. contract:appearance-interface
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/blender/materials.py
4. file:fluidSim_warp_blender51/fspt/contracts.py

**Negative control:** Remove an inventoried family, reuse a stable task ID for two families, omit an existing parent dependency, clear expansion_required before independent review, or declare an uninspected inventory empty; the expansion/coverage audit must reject each.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
