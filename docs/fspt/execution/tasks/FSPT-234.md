# FSPT-234 — Implement principal-scoped status, execution and cancellation reconciliation

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Lost responses need one stable lookup boundary and exact principal scoping. |
| Phase / milestones | Conditional gateway and native interop / LG1, LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-222](FSPT-222.md), [FSPT-220](FSPT-220.md), [FSPT-233](FSPT-233.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Reviewed launch-ID API names from schema discovery; do not assume proposed names are deployed.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Implement the reviewed status/execute/cancel interfaces keyed by authenticated principal and original launch ID.
2. Return durable attempt state after lost claim/bind/ready responses without allocating another lease or process.
3. Separate cancellation acknowledgment from process/job/listener termination and expose cleanup_pending truthfully.
4. Add cross-principal access and stale/unknown launch-ID rejection tests at the external request boundary.

## Proven completion gate

1. Only the correct principal can inspect, execute or cancel the scoped attempt.
2. A lost response is recoverable using the original ID without duplicate work.
3. Cancel acknowledgment does not claim completed cleanup.

## Outputs

1. launch-reconciliation-change.diff
2. scoped-operation-results.json

## Evidence to submit

1. reconciliation.diff
2. principal-scoped-results.json
3. lost-response-reconciliation.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R8
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T2
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T3

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-source-writer

**Negative control:** Use the correct launch ID from a different principal and replay a cancelled ID; reject unauthorized execution without hiding terminal history.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
