# FSPT-533 — Review completed instance receipts: qualify Windows installed joint performance and sustained visible output

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-432](FSPT-432.md), [FSPT-422](FSPT-422.md), [FSPT-434](FSPT-434.md), [FSPT-435](FSPT-435.md), [FSPT-436](FSPT-436.md), [FSPT-437](FSPT-437.md), [FSPT-438](FSPT-438.md), [FSPT-439](FSPT-439.md), [FSPT-440](FSPT-440.md), [FSPT-441](FSPT-441.md), [FSPT-442](FSPT-442.md), [FSPT-443](FSPT-443.md), [FSPT-444](FSPT-444.md), [FSPT-445](FSPT-445.md), [FSPT-446](FSPT-446.md), [FSPT-447](FSPT-447.md), [FSPT-448](FSPT-448.md), [FSPT-449](FSPT-449.md), [FSPT-450](FSPT-450.md), [FSPT-451](FSPT-451.md), [FSPT-452](FSPT-452.md), [FSPT-453](FSPT-453.md), [FSPT-454](FSPT-454.md), [FSPT-455](FSPT-455.md), [FSPT-456](FSPT-456.md), [FSPT-457](FSPT-457.md), [FSPT-458](FSPT-458.md), [FSPT-459](FSPT-459.md), [FSPT-460](FSPT-460.md), [FSPT-461](FSPT-461.md), [FSPT-462](FSPT-462.md), [FSPT-463](FSPT-463.md), [FSPT-464](FSPT-464.md), [FSPT-465](FSPT-465.md), [FSPT-466](FSPT-466.md), [FSPT-467](FSPT-467.md), [FSPT-468](FSPT-468.md), [FSPT-469](FSPT-469.md), [FSPT-470](FSPT-470.md), [FSPT-471](FSPT-471.md), [FSPT-472](FSPT-472.md), [FSPT-473](FSPT-473.md), [FSPT-474](FSPT-474.md), [FSPT-475](FSPT-475.md), [FSPT-476](FSPT-476.md), [FSPT-477](FSPT-477.md), [FSPT-478](FSPT-478.md), [FSPT-479](FSPT-479.md), [FSPT-480](FSPT-480.md), [FSPT-481](FSPT-481.md), [FSPT-482](FSPT-482.md), [FSPT-483](FSPT-483.md), [FSPT-484](FSPT-484.md), [FSPT-485](FSPT-485.md), [FSPT-486](FSPT-486.md), [FSPT-487](FSPT-487.md), [FSPT-488](FSPT-488.md), [FSPT-489](FSPT-489.md), [FSPT-490](FSPT-490.md), [FSPT-491](FSPT-491.md), [FSPT-492](FSPT-492.md), [FSPT-493](FSPT-493.md), [FSPT-494](FSPT-494.md), [FSPT-495](FSPT-495.md), [FSPT-496](FSPT-496.md), [FSPT-497](FSPT-497.md), [FSPT-498](FSPT-498.md), [FSPT-499](FSPT-499.md), [FSPT-500](FSPT-500.md), [FSPT-501](FSPT-501.md), [FSPT-502](FSPT-502.md), [FSPT-503](FSPT-503.md), [FSPT-504](FSPT-504.md), [FSPT-505](FSPT-505.md), [FSPT-506](FSPT-506.md), [FSPT-507](FSPT-507.md), [FSPT-508](FSPT-508.md), [FSPT-509](FSPT-509.md), [FSPT-510](FSPT-510.md), [FSPT-511](FSPT-511.md), [FSPT-512](FSPT-512.md), [FSPT-513](FSPT-513.md), [FSPT-514](FSPT-514.md), [FSPT-515](FSPT-515.md), [FSPT-516](FSPT-516.md), [FSPT-517](FSPT-517.md), [FSPT-518](FSPT-518.md), [FSPT-519](FSPT-519.md), [FSPT-520](FSPT-520.md), [FSPT-521](FSPT-521.md), [FSPT-522](FSPT-522.md), [FSPT-523](FSPT-523.md), [FSPT-524](FSPT-524.md), [FSPT-525](FSPT-525.md), [FSPT-526](FSPT-526.md), [FSPT-527](FSPT-527.md), [FSPT-528](FSPT-528.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. All frozen source matrix/profile/reference rows and exact Windows package identity; independently accepted adapter commands.

## Files / inspected seams

1. PROPOSED: tools/profiling/profile_fspt_joint.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. tools/gate/fspt_contract.py
4. tests/acceptance/blender_fspt_async_live_acceptance.py
5. tools/gate/fspt_evidence.py
6. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
7. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Read the current accepted receipt for each required instance and each explicitly selected conditional instance; preserve exact candidate, package, verifier, runtime and profile boundaries.
2. Reconcile the finite instance matrix against the frozen source requirement. Mark unselected alternatives explicitly outside the claim; a missing required result remains open.
3. Submit the matrix and immutable receipt hashes for independent review. Reuse these accepted originals; do not launch another aggregate implementation, native test or soak.

## Proven completion gate

1. Every unconditional required instance is ACCEPTED with original evidence for the same compatible claim/candidate; no missing, failed, blocked, duplicated or stale row is counted.
2. Every route/profile declared selected by the applicable existing decision has its own ACCEPTED instance; unselected conditional rows are explicitly outside the claim.
3. The matrix links exact task IDs, submission/review hashes, source/package/runtime identity and durable originals; no extra runtime run or broader qualification is inferred.
4. The accepted FIXED 1,000,000-triangle profile receipts for this exact source or installed platform include at least one separately identified quality-passing frozen Live profile with ≥30 newly traced completed images/s and nearest-rank p95 interval ≤33⅓ ms. Report the 60-images/s point separately; no other profile inherits the winning result.
5. The installed functional ≥600-second requirement has an independently accepted explicit checklist/result: either the exact matching installed authored-Dam-Break 1-spp performance-soak receipt with all functional key/progress/lifecycle/visual-coverage and candidate inputs matching, or an accepted separately numbered successor. A performance-only, incompatible or unperformed functional soak cannot satisfy this assertion. This review launches no extra soak.

## Outputs

1. Accepted bounded matrix of the independently completed instance receipts.

## Evidence to submit

1. instance-matrix.json
2. instance-receipt-hashes.json
3. matrix-review.md
4. accepted-installed-functional-soak-checklist.json
5. functional-soak-input-equivalence.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C14; Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Required instance tasks:** FSPT-436, FSPT-437, FSPT-438, FSPT-439, FSPT-440, FSPT-441, FSPT-442, FSPT-443, FSPT-444, FSPT-445, FSPT-446, FSPT-447, FSPT-448, FSPT-449, FSPT-450, FSPT-451, FSPT-452, FSPT-453, FSPT-454, FSPT-455, FSPT-456, FSPT-457, FSPT-458, FSPT-459, FSPT-460, FSPT-461, FSPT-462, FSPT-463, FSPT-464, FSPT-465, FSPT-466, FSPT-467, FSPT-468, FSPT-469, FSPT-470, FSPT-471, FSPT-472, FSPT-473, FSPT-474, FSPT-475, FSPT-476, FSPT-477, FSPT-478, FSPT-479, FSPT-480, FSPT-481, FSPT-482, FSPT-483, FSPT-484, FSPT-485, FSPT-486, FSPT-487, FSPT-488, FSPT-489, FSPT-490, FSPT-491, FSPT-492, FSPT-493, FSPT-494, FSPT-495, FSPT-496, FSPT-497, FSPT-498, FSPT-499, FSPT-500, FSPT-501, FSPT-502, FSPT-503, FSPT-504, FSPT-505, FSPT-506, FSPT-507, FSPT-508, FSPT-509, FSPT-510, FSPT-511, FSPT-512, FSPT-513, FSPT-514, FSPT-515, FSPT-516, FSPT-517, FSPT-518, FSPT-519, FSPT-520, FSPT-521, FSPT-522, FSPT-523, FSPT-524, FSPT-525, FSPT-526, FSPT-527, FSPT-528.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
