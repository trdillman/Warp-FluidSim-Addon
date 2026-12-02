# FSPT-222 — Implement one durable exclusive acquisition and launch reconciliation

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Integrate reviewed identity and reservation policy without changing broker ownership. |
| Phase / milestones | Conditional gateway and native interop / LG1 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-218](FSPT-218.md), [FSPT-220](FSPT-220.md), [FSPT-221](FSPT-221.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Frozen schemas, principals, budgets and discovered broker acquire implementation.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Add failing same-principal/launch-ID/digest retry and changed-input controls through the discovered request boundary.
2. Persist one fenced attempt and invoke exactly one ordinary queued exclusive acquisition for the qualification launch.
3. Reconcile identical retries to the recorded attempt before any queue or process operation; retain the attempt after failure.
4. Run focused source tests including omitted-mode compatibility and loss of the acquisition response.

## Proven completion gate

1. A new qualifying acquire request causes exactly one normal broker acquisition.
2. Identical retry returns the same attempt/reservation; changed digest or principal fails without another acquisition.
3. Failed and timed-out attempts remain durable and distinguishable from success.

## Outputs

1. acquisition-change.diff
2. acquisition-host-results.json

## Evidence to submit

1. acquisition.diff
2. acquisition-positive-negative.json
3. reservation-call-trace.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R1
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R4
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T3

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-source-writer

**Negative control:** Lose the acquire reply and repeat the same request; the reservation counter stays one. Change the descriptor under the same ID; reject before queueing.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
