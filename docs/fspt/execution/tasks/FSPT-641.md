# FSPT-641 — Perform independent lifecycle, performance and packaging review

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The second independent review must test completeness and lifetime claims at every actual boundary. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-427](FSPT-427.md), [FSPT-428](FSPT-428.md), [FSPT-426](FSPT-426.md), [FSPT-533](FSPT-533.md), [FSPT-534](FSPT-534.md), [FSPT-535](FSPT-535.md), [FSPT-637](FSPT-637.md), [FSPT-639](FSPT-639.md) |
| Advisory effort | [75, 180] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Immutable source/verifier/package set used by reviewer A; full raw failures and source/installed/native/performance/platform evidence.

## Files / inspected seams

1. tools/run_production_gate.py
2. tools/gate/qualification.py
3. tools/gate/fspt_evidence.py
4. tools/gate/fspt_contract.py
5. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
6. tests/render/fixtures/fspt_acceptance_contract_v1.json
7. docs/RELEASING.md

## Work steps

1. Audit publication/epoch/route identity, solver/bake ownership, source-copy/all-reader/graphics retirement, two-slot bounds and actual public lifecycle receipts.
2. Recompute key joint and established release budget results from raw data and inspect completed-state clocks, actual image freshness and memory/quality coupling.
3. Inspect loaded identities, source/archive parity, fresh installs, supported Windows/Linux matrices, full-gate coverage and conclusive uninstall/terminal evidence.
4. Submit independent findings before viewing reviewer A’s report; include selected gateway modes only when claimed, with their own complete evidence.

## Proven completion gate

1. No unresolved critical/high rendering, data-integrity, lifecycle, measurement or packaging defect remains.
2. Every mandatory source/installed/native/performance/platform result is present and passing on the same immutable candidate.
3. Sampling limits, failed attempts and unresolved historical incidents are retained; source-only/evaluator-only evidence is not promoted.

## Outputs

1. independent-lifecycle-performance-review.json

## Evidence to submit

1. independent-lifecycle-performance-review.json
2. reviewer-recomputed-metrics.json
3. lifecycle-packaging-finding-dispositions.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance; Parallel agents and handoffs
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §9

## Shared resource locks

1. independent-lifecycle-review

**Negative control:** Omit one required row, replace a loaded identity, hide a failed attempt or count a cancelled job as drained; the review rejects readiness.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
