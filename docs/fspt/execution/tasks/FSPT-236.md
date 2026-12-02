# FSPT-236 — Implement durable restart and protected reaper recovery

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Restart and legacy reaper races must preserve durable fencing under uncertainty. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-235](FSPT-235.md), [FSPT-222](FSPT-222.md) |
| Advisory effort | [75, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Discovered persistence, startup recovery and watchdog/reaper paths.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Model durable attempt transitions using actual persisted records and retained process identities.
2. Recover process/job/listener ownership after gateway or broker restart before admitting another reservation.
3. Prevent legacy mutators/reapers from releasing protected active or cleanup-pending records.
4. Retain a blocked GPU fence and actionable reconciliation evidence if durable state or job emptiness cannot be established.

## Proven completion gate

1. Restart cannot duplicate a process/claim/reservation or clear a live/uncertain fence.
2. Legacy reapers cannot mutate protected active attachment/attempt records.
3. Recovery uses exact PID/FILETIME/job evidence and records unresolved states explicitly.

## Outputs

1. recovery-change.diff
2. restart-reaper-host-results.json

## Evidence to submit

1. recovery.diff
2. restart-reaper-races.json
3. durable-history-replay.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Failure recovery requirements
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T6

## Shared resource locks

1. broker-source-writer
2. external:discovered-controller-or-gateway
3. gateway-source-writer

**Negative control:** Crash the supervisor after binding, restart the broker and race the legacy reaper; no early regrant or guessed-PID cleanup occurs.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
