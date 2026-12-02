# FSPT-225 — Implement atomic attachment claim with zero acquisitions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Atomic claim and one-use semantics cross authority, concurrency and recovery boundaries. |
| Phase / milestones | Conditional gateway and native interop / LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-222](FSPT-222.md), [FSPT-223](FSPT-223.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Reviewed descriptor and grant interfaces; shared durable attempt mechanism.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Add failing concurrent claim, same-ID retry, changed-digest and post-claim failure controls under the actual broker lock.
2. Atomically verify current grant scope and descriptor, consume the launch opportunity and record the attachment before launch.
3. Return the same recorded attempt to the same principal/ID/digest even after grant expiry; current dispatch eligibility remains separately checked.
4. Prove every attachment path has zero acquisition calls and no acquisition fallback, including failed claims.

## Proven completion gate

1. Exactly one of two grants racing for the same eligible lease can win.
2. Accepted-claim failure consumes the launch opportunity; a new claim cannot relaunch it.
3. Same-request reconciliation survives grant expiry without a new claim or acquisition.
4. Original owner retains reservation renewal/release authority.

## Outputs

1. attachment-claim-change.diff
2. claim-race-results.json

## Evidence to submit

1. claim-implementation.diff
2. claim-race-journal.json
3. acquisition-counter.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R2
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R4
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Failure recovery requirements
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T3

## Shared resource locks

1. broker-source-writer
2. external:discovered-controller-or-gateway

**Negative control:** Race two distinct claims, lose the winning response, expire its grant and retry the original ID; one attachment, zero acquisitions and no duplicate process result.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
