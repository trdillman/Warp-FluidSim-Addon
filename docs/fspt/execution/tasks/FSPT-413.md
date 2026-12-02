# FSPT-413 — Review completed instance receipts: measure FIXED 1,000,000 triangles at all three Live profiles

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-317](FSPT-317.md), [FSPT-291](FSPT-291.md), [FSPT-304](FSPT-304.md), [FSPT-322](FSPT-322.md), [FSPT-323](FSPT-323.md), [FSPT-324](FSPT-324.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen performance matrix, exact command/budget manifest, tier fixture/reference hashes and independently reviewed measurement harness.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Read the current accepted receipt for each required instance and each explicitly selected conditional instance; preserve exact candidate, package, verifier, runtime and profile boundaries.
2. Reconcile the finite instance matrix against the frozen source requirement. Mark unselected alternatives explicitly outside the claim; a missing required result remains open.
3. Submit the matrix and immutable receipt hashes for independent review. Reuse these accepted originals; do not launch another aggregate implementation, native test or soak.

## Proven completion gate

1. Every unconditional required instance is ACCEPTED with original evidence for the same compatible claim/candidate; no missing, failed, blocked, duplicated or stale row is counted.
2. Every route/profile declared selected by the applicable existing decision has its own ACCEPTED instance; unselected conditional rows are explicitly outside the claim.
3. The matrix links exact task IDs, submission/review hashes, source/package/runtime identity and durable originals; no extra runtime run or broader qualification is inferred.
4. The accepted FIXED 1,000,000-triangle profile receipts for this exact source or installed platform include at least one separately identified quality-passing frozen Live profile with ≥30 newly traced completed images/s and nearest-rank p95 interval ≤33⅓ ms. Report the 60-images/s point separately; no other profile inherits the winning result.

## Outputs

1. Accepted bounded matrix of the independently completed instance receipts.

## Evidence to submit

1. instance-matrix.json
2. instance-receipt-hashes.json
3. matrix-review.md

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/profiles/joint_live/protocol
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Solver overhead benchmark

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Required instance tasks:** FSPT-322, FSPT-323, FSPT-324.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
