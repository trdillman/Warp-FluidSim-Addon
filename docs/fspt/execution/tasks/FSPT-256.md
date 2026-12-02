# FSPT-256 — Actual attach_existing instance of Prove restart, reaper and orphan recovery on Windows

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Recovery acceptance requires actual process survival across service loss. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | WIN_HOST |
| Required baseline | False |
| Dependencies | [FSPT-236](FSPT-236.md), [FSPT-247](FSPT-247.md), [FSPT-253](FSPT-253.md), [FSPT-225](FSPT-225.md), [FSPT-241](FSPT-241.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Isolated restartable gateway/broker and owned inert job; legacy-mutator source locations.
2. Post-claim TTL/owner-release/reaper stimuli target the separately owned isolated broker fixture using its authenticated owner; they do not mutate or retire an outer delegated execution reservation.
3. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Use the separately owned isolated broker fixture and its authenticated fixture owner for destructive fault stimuli; keep the outer execution reservation untouched. Lose the gateway after binding while the inert child remains alive, then restart from durable records.
2. Restart the broker and race reaper/legacy mutation against active and cleanup-pending records.
3. Reconcile exact process incarnation and listener before allowing scheduler reuse; preserve uncertain cases as fenced.
4. Replay persisted history after final cleanup and verify that neither duplicate work nor an early reservation occurred.

## Proven completion gate

1. Every restart/race preserves the protected reservation until conclusive cleanup.
2. No legacy path clears a live/uncertain fence or kills an unrelated process.
3. Terminal history remains recoverable and hash-consistent after all involved processes retire.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual attach_existing instance of Prove restart, reaper and orphan recovery on Windows.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-255_attach_existing/windows-recovery-races.json
2. FSPT-255_attach_existing/service-restart-journal.json
3. FSPT-255_attach_existing/reaper-race-history.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Failure recovery requirements

## Shared resource locks

1. isolated-gateway-integration
2. native:gpu
3. windows-owned-inert-job

**Negative control:** Delete access to one ownership observation during recovery; the result remains blocked/fenced instead of inferred clean.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
