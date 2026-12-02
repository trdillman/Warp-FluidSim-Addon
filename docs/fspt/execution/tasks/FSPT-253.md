# FSPT-253 — Actual attach_existing instance of Prove owner-release drain and no early regrant on Windows

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An owner release or cancel must not free the slot while owned work survives. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | WIN_HOST |
| Required baseline | False |
| Dependencies | [FSPT-235](FSPT-235.md), [FSPT-247](FSPT-247.md), [FSPT-250](FSPT-250.md), [FSPT-225](FSPT-225.md), [FSPT-241](FSPT-241.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Controlled delayed-exit inert child; acquired and selected attachment modes.
2. Post-claim TTL/owner-release/reaper stimuli target the separately owned isolated broker fixture using its authenticated owner; they do not mutate or retire an outer delegated execution reservation.
3. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Use a separately owned isolated broker fixture to exerciseattach_existing delayed process/listener exit and cancellation; leave the outer reservation untouched.
2. Attempt a competing fixture reservation while owned fixture work remains; observe fencing until exact job/process/listener cleanup.
3. Exercise inaccessible/foreign listener, contamination and missing receipt cases without touching an unproven process/listener.
4. For the attachment fixture, invoke release only through its authenticated original fixture owner, verify cleanup_pending while work lives, and separately verify ordinary attachment settlement preserves an unreleased owner lease.

## Proven completion gate

1. This mode never grants a competing fixture reservation before proven owned cleanup.
2. Inaccessible or ambiguous listener state remains unresolved; cancellation acknowledgment is not terminal cleanup.
3. Ordinary attached-work settlement retains the original fixture owner’s unreleased lease and authority; a separately authenticated owner-release stimulus has truthful cleanup_pending/drain behavior.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual attach_existing instance of Prove owner-release drain and no early regrant on Windows.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. drain-attach_existing-results.json
2. drain-attach_existing-competing-reservation.json
3. drain-attach_existing-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R8
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization

## Shared resource locks

1. isolated-gateway-integration
2. native:gpu
3. windows-owned-inert-job

**Negative control:** Delay owned inert process exit after cancellation acknowledgment and request another fixture reservation; the fixture slot stays fenced until conclusive cleanup.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
