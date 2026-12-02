# FSPT-250 — Actual attach_existing instance of Prove post-claim epoch and TTL enforcement on an inert Windows job

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The recovered model lacks these invariants, so real dispatch must demonstrate them. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | WIN_HOST |
| Required baseline | False |
| Dependencies | [FSPT-233](FSPT-233.md), [FSPT-247](FSPT-247.md), [FSPT-225](FSPT-225.md), [FSPT-241](FSPT-241.md) |
| Advisory effort | [40, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Actual contained inert job and controllable isolated broker epoch/TTL/clock.
2. Post-claim TTL/owner-release/reaper stimuli target the separately owned isolated broker fixture using its authenticated owner; they do not mutate or retire an outer delegated execution reservation.
3. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Use the separately owned isolated broker fixture and its authenticated fixture owner for destructive fault stimuli; keep the outer execution reservation untouched. Run separate queue and startup timeout controls and reject insufficient remaining execution/drain budget.
2. After successful claim/bind, change the epoch before resume and tighten TTL before a later dispatch.
3. Attempt renewal beyond the original attempt deadline; observe the immutable execution cap.
4. Cancel before spawn and during inert work; join acknowledgment, dispatch stop and actual drain timestamps.

## Proven completion gate

1. No invalid epoch/TTL/deadline dispatch executes, including after a previously valid claim.
2. Renewal does not extend the original attempt cap.
3. Each timeout/cancel records the correct stage and truthful later terminal state.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual attach_existing instance of Prove post-claim epoch and TTL enforcement on an inert Windows job.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-249_attach_existing/windows-epoch-ttl-budget.json
2. FSPT-249_attach_existing/monotonic-boundary-events.json
3. FSPT-249_attach_existing/inert-dispatch-markers.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R5
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6

## Shared resource locks

1. isolated-gateway-integration
2. native:gpu
3. windows-owned-inert-job

**Negative control:** The child emits a marker only if dispatched; after epoch/TTL invalidation the forbidden marker is absent and explicit eligibility refusal is present.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
