# FSPT-244 — Actual attach_existing instance of Run durable duplicate, changed-retry and response-loss integration

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Race/retry behavior is defined by the recorded attempt, not an in-memory model. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-222](FSPT-222.md), [FSPT-234](FSPT-234.md), [FSPT-236](FSPT-236.md), [FSPT-237](FSPT-237.md), [FSPT-225](FSPT-225.md), [FSPT-241](FSPT-241.md) |
| Advisory effort | [45, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Actual isolated gateway/broker persistence and fault injection at acquire, bind and readiness replies.
2. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Lose acquisition/claim, bind and readiness responses at the actualattach_existing boundary and retry only the same principal/launch ID/digest.
2. Race identical and changed-descriptor retries, including restart before reconciliation; count durable attempts and real launches.
3. Race two grants for one eligible fixture lease and prove one winning claim with zero acquisitions.
4. Retain this mode’s failed/active/terminal history and verify a consumed accepted opportunity cannot relaunch.

## Proven completion gate

1. Same-principal/ID/digest retry reconciles exactly the original durable attempt across reply loss/restart.
2. Changed inputs/principal cannot inherit authority or create a second process.
3. This attachment path has one winning claim,zero acquisitions/no fallback and no relaunch after accepted-claim failure.

## Outputs

1. One independently reviewable result for this exact instance: Actual attach_existing instance of Run durable duplicate, changed-retry and response-loss integration.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. idempotency-attach_existing-results.json
2. idempotency-attach_existing-durable-journal.json
3. idempotency-attach_existing-counts.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T3
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Failure recovery requirements

## Shared resource locks

1. isolated-gateway-integration

**Negative control:** Drop the ready reply, issue duplicate and changed-digest requests, then restart; only the identical request reconciles the one original attempt.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
