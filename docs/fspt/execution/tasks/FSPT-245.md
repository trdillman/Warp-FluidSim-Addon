# FSPT-245 — Actual acquire_exclusive instance of Prove real inert Windows job containment and listener binding

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Only a real owned Windows child can qualify Job Object and FILETIME behavior. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | WIN_HOST |
| Required baseline | False |
| Dependencies | [FSPT-226](FSPT-226.md), [FSPT-229](FSPT-229.md), [FSPT-238](FSPT-238.md), [FSPT-242](FSPT-242.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** acquire_exclusive is selected for implementation/qualification.

## Exact instance

```json
{
  "mode": "acquire_exclusive"
}
```

## Inputs

1. Reviewed inert executable/fixture discovered in FSPT-214; actual Windows host; no Blender/GPU workload.
2. Execute only this named instance: {"mode": "acquire_exclusive"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Launch the pinned inert child suspended through the actual isolated gateway and bounded job path.
2. Observe bind-before-resume, executable/PID/FILETIME, child descendants, resource limits and exact listener attribution.
3. Inject job assignment, identity, bootstrap and readiness failures, including PID-reuse and foreign-listener controls.
4. Verify only owned jobs/profile resources are drained and all terminal process/job/listener records reconcile.

## Proven completion gate

1. The real process never runs outside its verified bounded job or before binding.
2. False readiness and reused PID cases reject using creation FILETIME/executable evidence.
3. Unrelated process/listener/profile state remains unchanged; no second IFEO acquisition occurs.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Actual acquire_exclusive instance of Prove real inert Windows job containment and listener binding.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-246_acquire_exclusive/windows-inert-containment.json
2. FSPT-246_acquire_exclusive/process-job-listener-events.json
3. FSPT-246_acquire_exclusive/terminal-handles-receipt.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T4
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG3

## Shared resource locks

1. isolated-gateway-integration
2. native:gpu
3. windows-owned-inert-job

**Negative control:** A separately owned listener occupies the expected port; readiness fails without terminating that listener.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
