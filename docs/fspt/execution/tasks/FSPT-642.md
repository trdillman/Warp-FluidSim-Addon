# FSPT-642 — Additional completeness check only for declared new gateway/native routes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Technical acceptance must be complete while merge/release authority remains with the owner. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-219](FSPT-219.md) |
| Advisory effort | [40, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** At least one new gateway/native route is claimed by the delivered package.

## Exact instance

```json
{
  "claim": "selected gateway/native matrix"
}
```

## Inputs

1. All final immutable source/installed/native/performance/platform/review/backup records; selected optional-route evidence only where claimed.
2. Execute only this named instance: {"claim": "selected gateway/native matrix"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. docs/RELEASING.md
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Read the existing declared route-decision receipts and select only the new gateway/native modes/transports actually claimed.
2. Require complete exact-source and installed native binding for every selected mode/transport, including authority and mode-correct terminal evidence.
3. Check matching candidate/package identity against baseline technical evidence and retain unselected modes as explicitly outside the claim.
4. Seal the selected-route evidence without running another aggregate native job or authorizing merge/release.

## Proven completion gate

1. Every selected new route has complete passing gateway_bound evidence at its exact tested scope.
2. A missing selected attachment/transport receipt fails that claim; an unselected route remains Not applicable rather than an artificial blocker.
3. Owner lease authority and mode-correct cleanup are preserved; no direct-v1/model/SDK-only proof substitutes for authenticated-v2 FSPT qualification.

## Outputs

1. One independently reviewable result for this exact instance: Additional completeness check only for declared new gateway/native routes.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. selected-route-release-evidence.json
2. selected-route-required-result-index.json

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence; Next reviewable checkpoints
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7

## Shared resource locks

1. final-evidence-seal

**Negative control:** Insert historical direct-v1 or SDK-only evidence for a selected authenticated-v2 installed FSPT route; the selected-route verdict rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
