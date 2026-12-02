# FSPT-419 — Review completed instance receipts: qualify the real adaptive scheduler and interaction cases

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-317](FSPT-317.md), [FSPT-316](FSPT-316.md), [FSPT-123](FSPT-123.md), [FSPT-033](FSPT-033.md), [FSPT-349](FSPT-349.md), [FSPT-350](FSPT-350.md), [FSPT-351](FSPT-351.md), [FSPT-352](FSPT-352.md), [FSPT-353](FSPT-353.md), [FSPT-354](FSPT-354.md), [FSPT-355](FSPT-355.md), [FSPT-356](FSPT-356.md), [FSPT-357](FSPT-357.md), [FSPT-358](FSPT-358.md), [FSPT-359](FSPT-359.md), [FSPT-360](FSPT-360.md), [FSPT-361](FSPT-361.md), [FSPT-362](FSPT-362.md), [FSPT-363](FSPT-363.md), [FSPT-364](FSPT-364.md), [FSPT-365](FSPT-365.md), [FSPT-366](FSPT-366.md), [FSPT-367](FSPT-367.md), [FSPT-368](FSPT-368.md), [FSPT-369](FSPT-369.md), [FSPT-370](FSPT-370.md), [FSPT-371](FSPT-371.md), [FSPT-372](FSPT-372.md), [FSPT-373](FSPT-373.md), [FSPT-374](FSPT-374.md), [FSPT-375](FSPT-375.md), [FSPT-376](FSPT-376.md), [FSPT-377](FSPT-377.md), [FSPT-378](FSPT-378.md), [FSPT-379](FSPT-379.md), [FSPT-380](FSPT-380.md), [FSPT-381](FSPT-381.md), [FSPT-382](FSPT-382.md), [FSPT-383](FSPT-383.md), [FSPT-384](FSPT-384.md), [FSPT-385](FSPT-385.md), [FSPT-386](FSPT-386.md), [FSPT-387](FSPT-387.md), [FSPT-388](FSPT-388.md), [FSPT-389](FSPT-389.md), [FSPT-390](FSPT-390.md), [FSPT-391](FSPT-391.md), [FSPT-392](FSPT-392.md), [FSPT-393](FSPT-393.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen scenario matrix and actual adaptive scheduler; no replayed-demand substitution.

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

## Outputs

1. Accepted bounded matrix of the independently completed instance receipts.

## Evidence to submit

1. instance-matrix.json
2. instance-receipt-hashes.json
3. matrix-review.md

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4–6
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/joint_live
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C5/C6/C11/C12

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Required instance tasks:** FSPT-349, FSPT-350, FSPT-351, FSPT-352, FSPT-353, FSPT-354, FSPT-355, FSPT-356, FSPT-357, FSPT-358, FSPT-359, FSPT-360, FSPT-361, FSPT-362, FSPT-363, FSPT-364, FSPT-365, FSPT-366, FSPT-367, FSPT-368, FSPT-369, FSPT-370, FSPT-371, FSPT-372, FSPT-373, FSPT-374, FSPT-375, FSPT-376, FSPT-377, FSPT-378, FSPT-379, FSPT-380, FSPT-381, FSPT-382, FSPT-383, FSPT-384, FSPT-385, FSPT-386, FSPT-387, FSPT-388, FSPT-389, FSPT-390, FSPT-391, FSPT-392, FSPT-393.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
