# FSPT-146 — Review complete coverage of inventoried procedural texture families

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A single read-only coverage verdict must verify every finite inventoried procedural family has its own accepted implementation task and evidence; the parent is never reused as an implementation instance. |
| Phase / milestones | P4 / P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-131](FSPT-131.md), [FSPT-137](FSPT-137.md) |
| Advisory effort | 45–90; implementation remains in separately numbered child tasks |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Inventory expansion required:** this coverage parent cannot be claimed until its finite child tasks and reviewed expansion/no-child receipt are published. See [inventory expansion](../EXPAND_INVENTORY.md).

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-125 and FSPT-126 finite native inventory, required representative scene coverage and accepted compatibility semantics
4. Independently reviewed FSPT-126.family-expansion-receipt.json mapping every discovered unverified family to a newly appended stable FSPT child task; all original parent dependencies remain intact
5. All mapped child tasks independently ACCEPTED with immutable definition, candidate, reference/control and submission/review hashes; an empty set requires explicit native proof and reviewed no-child receipt

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_material_translation.py

## Work steps

1. Before claiming, verify expansion_required was cleared only after independent plan review and the parent's original dependencies plus every required new child ID are present and accepted; do not implement a family inside this parent.
2. Compare the frozen native inventory and expansion receipt with the actual published child definitions and accepted receipts, checking complete one-to-one coverage of every discovered unverified required procedural texture family.
3. Check each family's finite required modes, socket/coordinate/seed semantics, certified reference samples and perturbation/refusal controls; preserve the reviewed numerical precision bounds and every frozen image gate.
4. Verify candidate/reference compatibility and actual source/native evidence scope for each family; an explicit no-child case needs the native inventory proof and its independent review. Do not promote host implementation evidence to full native appearance qualification.
5. Issue one immutable coverage verdict for this parent, retain all family-specific findings and leave coverage open if any row, control or accepted child receipt is missing.

## Proven completion gate

1. The expansion gate was independently reviewed before its flag was cleared; every original dependency remains and all newly required child tasks are accepted before parent coverage acceptance.
2. All required procedural families and modes map to independently accepted child tasks or explicitly scope-matched existing verified receipts; no accepted graph may silently ignore an unsupported procedural mode.
3. Every family retains its own stable task ID, bounded implementation gate, original proof and independent verdict; one aggregate PASS never substitutes for a missing family.
4. Empty-family closure is permitted only with actual native inventory proof and an explicit independently reviewed no-child receipt; an unknown or missing inventory cannot pass.
5. The coverage verdict preserves the frozen compatibility/optical requirements and declared evidence scope; native profile/appearance acceptance remains with its existing downstream gates.

## Outputs

1. FSPT-146.family-coverage.json: complete family-to-child/receipt mapping and exact bounded coverage verdict
2. FSPT-146.family-coverage-review.md: independent read-only findings and dispositions

## Evidence to submit

1. FSPT-146.family-coverage.json: native inventory/expansion hashes and exhaustive family-to-task-to-accepted-receipt mapping
2. FSPT-146.family-coverage-review.md: independent numerical/semantic coverage checks, negative controls and finding dispositions
3. FSPT-126.family-expansion-review.md plus explicit no-child reviewed receipt when the native inventory proves there are no additional families

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove one inventoried family/child receipt, reuse one child for unrelated families, replace native empty-inventory proof with an empty list, or remove an original dependency; the independent coverage audit must reject.

**If the gate fails:** Keep this required coverage parent and its descendants open. Do not clear expansion_required without accepted independent expansion review, implement work under this review-only task, omit an unverified family, or reuse a numbered task. Append a new stable child task for newly discovered required work through plan review while preserving prior IDs, definitions and evidence.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
