# FSPT-637 — Review completed instance receipts: qualify Linux installed public workflows, lifecycle and joint performance

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-123](FSPT-123.md), [FSPT-422](FSPT-422.md), [FSPT-031](FSPT-031.md), [FSPT-018](FSPT-018.md), [FSPT-537](FSPT-537.md), [FSPT-538](FSPT-538.md), [FSPT-539](FSPT-539.md), [FSPT-540](FSPT-540.md), [FSPT-541](FSPT-541.md), [FSPT-542](FSPT-542.md), [FSPT-543](FSPT-543.md), [FSPT-544](FSPT-544.md), [FSPT-545](FSPT-545.md), [FSPT-546](FSPT-546.md), [FSPT-547](FSPT-547.md), [FSPT-548](FSPT-548.md), [FSPT-549](FSPT-549.md), [FSPT-550](FSPT-550.md), [FSPT-551](FSPT-551.md), [FSPT-552](FSPT-552.md), [FSPT-553](FSPT-553.md), [FSPT-554](FSPT-554.md), [FSPT-555](FSPT-555.md), [FSPT-556](FSPT-556.md), [FSPT-557](FSPT-557.md), [FSPT-558](FSPT-558.md), [FSPT-559](FSPT-559.md), [FSPT-560](FSPT-560.md), [FSPT-561](FSPT-561.md), [FSPT-562](FSPT-562.md), [FSPT-563](FSPT-563.md), [FSPT-564](FSPT-564.md), [FSPT-565](FSPT-565.md), [FSPT-566](FSPT-566.md), [FSPT-567](FSPT-567.md), [FSPT-568](FSPT-568.md), [FSPT-569](FSPT-569.md), [FSPT-570](FSPT-570.md), [FSPT-571](FSPT-571.md), [FSPT-572](FSPT-572.md), [FSPT-573](FSPT-573.md), [FSPT-574](FSPT-574.md), [FSPT-575](FSPT-575.md), [FSPT-576](FSPT-576.md), [FSPT-577](FSPT-577.md), [FSPT-578](FSPT-578.md), [FSPT-579](FSPT-579.md), [FSPT-580](FSPT-580.md), [FSPT-581](FSPT-581.md), [FSPT-582](FSPT-582.md), [FSPT-583](FSPT-583.md), [FSPT-584](FSPT-584.md), [FSPT-585](FSPT-585.md), [FSPT-586](FSPT-586.md), [FSPT-587](FSPT-587.md), [FSPT-588](FSPT-588.md), [FSPT-589](FSPT-589.md), [FSPT-590](FSPT-590.md), [FSPT-591](FSPT-591.md), [FSPT-592](FSPT-592.md), [FSPT-593](FSPT-593.md), [FSPT-594](FSPT-594.md), [FSPT-595](FSPT-595.md), [FSPT-596](FSPT-596.md), [FSPT-597](FSPT-597.md), [FSPT-598](FSPT-598.md), [FSPT-599](FSPT-599.md), [FSPT-600](FSPT-600.md), [FSPT-601](FSPT-601.md), [FSPT-602](FSPT-602.md), [FSPT-603](FSPT-603.md), [FSPT-604](FSPT-604.md), [FSPT-605](FSPT-605.md), [FSPT-606](FSPT-606.md), [FSPT-607](FSPT-607.md), [FSPT-608](FSPT-608.md), [FSPT-609](FSPT-609.md), [FSPT-610](FSPT-610.md), [FSPT-611](FSPT-611.md), [FSPT-612](FSPT-612.md), [FSPT-613](FSPT-613.md), [FSPT-614](FSPT-614.md), [FSPT-615](FSPT-615.md), [FSPT-616](FSPT-616.md), [FSPT-617](FSPT-617.md), [FSPT-618](FSPT-618.md), [FSPT-619](FSPT-619.md), [FSPT-620](FSPT-620.md), [FSPT-621](FSPT-621.md), [FSPT-622](FSPT-622.md), [FSPT-623](FSPT-623.md), [FSPT-624](FSPT-624.md), [FSPT-625](FSPT-625.md), [FSPT-626](FSPT-626.md), [FSPT-627](FSPT-627.md), [FSPT-628](FSPT-628.md), [FSPT-629](FSPT-629.md), [FSPT-630](FSPT-630.md), [FSPT-631](FSPT-631.md), [FSPT-632](FSPT-632.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen Linux support/route matrix, native installed identity and exact source-equivalent fixtures/references/profiles.
2. The Linux functional ≥600-second soak binds the same exact installed authored-profile performance-soak receipt from FSPT-567 only if all functional assertions, visual coverage, quality and candidate inputs match; otherwise materialize a separate explicitly justified native instance.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/acceptance/blender_fspt_async_viewport_acceptance.py
4. tools/gate/fspt_evidence.py
5. tools/gate/fspt_contract.py
6. PROPOSED: tools/profiling/profile_fspt_joint.py
7. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
8. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
9. tests/render/fixtures/fspt_acceptance_contract_v1.json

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
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Required instance tasks:** FSPT-537, FSPT-538, FSPT-539, FSPT-540, FSPT-541, FSPT-542, FSPT-543, FSPT-544, FSPT-545, FSPT-546, FSPT-547, FSPT-548, FSPT-549, FSPT-550, FSPT-551, FSPT-552, FSPT-553, FSPT-554, FSPT-555, FSPT-556, FSPT-557, FSPT-558, FSPT-559, FSPT-560, FSPT-561, FSPT-562, FSPT-563, FSPT-564, FSPT-565, FSPT-566, FSPT-567, FSPT-568, FSPT-569, FSPT-570, FSPT-571, FSPT-572, FSPT-573, FSPT-574, FSPT-575, FSPT-576, FSPT-577, FSPT-578, FSPT-579, FSPT-580, FSPT-581, FSPT-582, FSPT-583, FSPT-584, FSPT-585, FSPT-586, FSPT-587, FSPT-588, FSPT-589, FSPT-590, FSPT-591, FSPT-592, FSPT-593, FSPT-594, FSPT-595, FSPT-596, FSPT-597, FSPT-598, FSPT-599, FSPT-600, FSPT-601, FSPT-602, FSPT-603, FSPT-604, FSPT-605, FSPT-606, FSPT-607, FSPT-608, FSPT-609, FSPT-610, FSPT-611, FSPT-612, FSPT-613, FSPT-614, FSPT-615, FSPT-616, FSPT-617, FSPT-618, FSPT-619, FSPT-620, FSPT-621, FSPT-622, FSPT-623, FSPT-624, FSPT-625, FSPT-626, FSPT-627, FSPT-628, FSPT-629, FSPT-630, FSPT-631, FSPT-632.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
