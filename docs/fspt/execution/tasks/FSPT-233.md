# FSPT-233 — Enforce live epoch, TTL and deadline before resume and dispatch

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Known model gaps require current authority checks at both execution boundaries. |
| Phase / milestones | Conditional gateway and native interop / LG1, LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-221](FSPT-221.md), [FSPT-226](FSPT-226.md), [FSPT-229](FSPT-229.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Original effective deadline, current broker state and process-incarnation binding.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Add failing post-claim epoch-change and tightened-TTL controls before resume and before every later dispatch.
2. Revalidate current lease/attachment, epoch, process incarnation, descriptor/device and effective monotonic deadline at each boundary.
3. Stop further submissions on cancel, revocation, contamination or shortened expiry while retaining ownership for drain.
4. Verify renewal can maintain owner lease rights but cannot extend the attempt deadline.

## Proven completion gate

1. A changed epoch or tightened expired TTL after claim prevents resume/dispatch for its intended reason.
2. Queue/startup/execution/drain limits are separately enforced and audited.
3. No dispatch begins beyond the earliest current effective deadline.

## Outputs

1. dispatch-eligibility-change.diff
2. epoch-ttl-controls.json

## Evidence to submit

1. dispatch-guard.diff
2. post-claim-epoch-ttl.json
3. deadline-timeline.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T5
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Known model limitations

## Shared resource locks

1. broker-source-writer
2. external:discovered-controller-or-gateway
3. gateway-source-writer

**Negative control:** Claim successfully, then change epoch or tighten TTL before dispatch; work is rejected even though the original claim was valid.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
