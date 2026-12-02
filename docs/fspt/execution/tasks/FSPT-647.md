# FSPT-647 — Complete required CUDA/evaluated product and Windows/Linux evidence; optional routes cannot become baseline prerequisites

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Technical acceptance must be complete while merge/release authority remains with the owner. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-643](FSPT-643.md), [FSPT-644](FSPT-644.md), [FSPT-646](FSPT-646.md), [FSPT-645](FSPT-645.md), [FSPT-535](FSPT-535.md), [FSPT-639](FSPT-639.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md), [FSPT-018](FSPT-018.md), [FSPT-034](FSPT-034.md), [FSPT-035](FSPT-035.md), [FSPT-431](FSPT-431.md) |
| Advisory effort | [40, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "claim": "required baseline"
}
```

## Inputs

1. All final immutable source/installed/native/performance/platform/review/backup records; selected optional-route evidence only where claimed.
2. Execute only this named instance: {"claim": "required baseline"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. docs/RELEASING.md
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Check all required baseline source/package/native/Windows/Linux/performance/incident/review/backup results against the sealed candidate.
2. Verify every mandatory baseline capability/instance has exactly one applicable accepted receipt and all failure history is retained.
3. Prepare the concrete technical acceptance and recovery/limitations packet, leaving owner merge/release authority separate.
4. Publish only the technical evidence result; do not merge, release, lower thresholds or upgrade the runtime.

## Proven completion gate

1. Every required baseline result is present, passing and exact-candidate-bound with no unresolved required incident or critical/high defect.
2. Windows/Linux, source/installed/native/performance and both independent review columns remain separately auditable.
3. Unselected optional gateway/native routes do not block this baseline verdict.
4. Technical acceptance carries no merge/release approval.

## Outputs

1. One independently reviewable result for this exact instance: Complete required CUDA/evaluated product and Windows/Linux evidence; optional routes cannot become baseline prerequisites.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. baseline-technical-release-evidence.json
2. baseline-required-result-index.json
3. owner-decision-packet.md

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence; Next reviewable checkpoints
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7

## Shared resource locks

1. final-evidence-seal

**Negative control:** Omit a required baseline Linux/240-frame/native-joint result or leave KEY-001 unexplained; baseline readiness fails.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
