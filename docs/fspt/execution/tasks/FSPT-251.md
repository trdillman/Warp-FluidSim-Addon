# FSPT-251 — Actual acquire_exclusive instance of Prove owner-release drain and no early regrant on Windows

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An owner release or cancel must not free the slot while owned work survives. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | WIN_HOST |
| Required baseline | False |
| Dependencies | [FSPT-235](FSPT-235.md), [FSPT-245](FSPT-245.md), [FSPT-248](FSPT-248.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** acquire_exclusive is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "acquire_exclusive"
}
```

## Inputs

1. Controlled delayed-exit inert child; acquired and selected attachment modes.
2. Post-claim TTL/owner-release/reaper stimuli target the separately owned isolated broker fixture using its authenticated owner; they do not mutate or retire an outer delegated execution reservation.
3. Execute only this named instance: {"mode": "acquire_exclusive"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Use a separately owned isolated broker fixture to exerciseacquire_exclusive delayed process/listener exit and cancellation; leave the outer reservation untouched.
2. Attempt a competing fixture reservation while owned fixture work remains; observe fencing until exact job/process/listener cleanup.
3. Exercise inaccessible/foreign listener, contamination and missing receipt cases without touching an unproven process/listener.
4. Verify the acquired fixture reservation retires only after conclusive owned drain; preserve uncertain states as fenced.

## Proven completion gate

1. This mode never grants a competing fixture reservation before proven owned cleanup.
2. Inaccessible or ambiguous listener state remains unresolved; cancellation acknowledgment is not terminal cleanup.
3. The acquired fixture reservation retires only after verified owned process/job/listener disappearance.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Actual acquire_exclusive instance of Prove owner-release drain and no early regrant on Windows.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. drain-acquire_exclusive-results.json
2. drain-acquire_exclusive-competing-reservation.json
3. drain-acquire_exclusive-terminal.json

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

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
