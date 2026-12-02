# FSPT-316 — Review completed instance receipts: generate and freeze workload-matched reference and mask evidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-192](FSPT-192.md), [FSPT-298](FSPT-298.md), [FSPT-299](FSPT-299.md), [FSPT-311](FSPT-311.md), [FSPT-303](FSPT-303.md), [FSPT-304](FSPT-304.md), [FSPT-305](FSPT-305.md), [FSPT-312](FSPT-312.md), [FSPT-313](FSPT-313.md), [FSPT-314](FSPT-314.md), [FSPT-306](FSPT-306.md), [FSPT-307](FSPT-307.md), [FSPT-308](FSPT-308.md), [FSPT-296](FSPT-296.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Appearance owner’s qualified reference/uncertainty pipeline and exact frozen workload geometry/state inputs.

## Files / inspected seams

1. PROPOSED: tools/fspt/build_qualification_fixtures.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Read the current accepted receipt for each required instance and each explicitly selected conditional instance; preserve exact candidate, package, verifier, runtime and profile boundaries.
2. Reconcile the finite instance matrix against the frozen source requirement. Mark unselected alternatives explicitly outside the claim; a missing required result remains open.
3. Submit the matrix and immutable receipt hashes for independent review. Reuse these accepted originals; do not launch another aggregate implementation, native test or soak.

## Proven completion gate

1. Every unconditional required instance is ACCEPTED with original evidence for the same compatible claim/candidate; no missing, failed, blocked, duplicated or stale row is counted.
2. Every route/profile declared selected by the applicable existing decision has its own ACCEPTED instance; unselected conditional rows are explicitly outside the claim.
3. The matrix links exact task IDs, submission/review hashes, source/package/runtime identity and durable originals; no extra runtime run or broader qualification is inferred.

## Outputs

1. Accepted bounded matrix of the independently completed instance receipts.

## Evidence to submit

1. instance-matrix.json
2. instance-receipt-hashes.json
3. matrix-review.md

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6
2. tests/render/fixtures/fspt_acceptance_contract_v1.json quality
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Frozen image gates

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Required instance tasks:** FSPT-303, FSPT-304, FSPT-305, FSPT-312, FSPT-313, FSPT-314, FSPT-306, FSPT-307, FSPT-308, FSPT-296.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
