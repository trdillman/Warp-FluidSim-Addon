# FSPT-239 — Actual attach_existing instance of Run actual gateway schema and mode integration controls

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded external-shape tests must exercise the real gateway/fake-broker seam. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-222](FSPT-222.md), [FSPT-218](FSPT-218.md), [FSPT-237](FSPT-237.md), [FSPT-225](FSPT-225.md) |
| Advisory effort | [30, 70] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Isolated gateway instance and injected broker using actual production boundary; selected mode inventory.
2. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Start the actual isolated gateway/broker integration at the reviewed schema and exercise only theattach_existing qualification path.
2. Check this mode’s valid shape, unknown/mixed fields/IDs, invalid class and reused/offloaded qualification refusals; inspect ordinary omitted-mode compatibility separately from an attached launch.
3. Count actual broker acquisition calls for this mode: exactly0; retain redacted request/attempt results.
4. Record this mode’s independent schema/mode outcome without waiting for a sibling mode.

## Proven completion gate

1. Thisattach_existing positive path performs exactly0 broker acquisitions and no forbidden fallback.
2. This mode rejects unknown/mixed fields/IDs and wrong qualification runtime before launch for the intended reason.
3. No sibling mode result substitutes for this external-boundary evidence; omitted-mode compatibility remains intact.

## Outputs

1. One independently reviewable result for this exact instance: Actual attach_existing instance of Run actual gateway schema and mode integration controls.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. schema-attach_existing-results.json
2. schema-attach_existing-raw-redacted.json
3. schema-attach_existing-acquisition-count.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T1
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG3

## Shared resource locks

1. isolated-gateway-integration

**Negative control:** Submit mixed fields or a competing ID throughattach_existing; rejection must occur before a forbidden acquisition/launch.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
