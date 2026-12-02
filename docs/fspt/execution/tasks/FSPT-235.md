# FSPT-235 — Implement truthful drain, settlement and no-early-regrant fencing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Lease retirement is unsafe unless exact process/job/listener emptiness is proven. |
| Phase / milestones | Conditional gateway and native interop / LG1, LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-226](FSPT-226.md), [FSPT-229](FSPT-229.md), [FSPT-233](FSPT-233.md), [FSPT-234](FSPT-234.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Owned process handles, broker fencing and reviewed terminal receipt semantics.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Test delayed exit, inaccessible listener, foreign listener, missing return code and owner release while work runs.
2. Stop submissions and drain only the owned job; collect process/job disappearance, conclusive listener closure, end reason and exact exit code.
3. Retire acquired reservations only after verified drain; settle attached work while leaving the original owner lease and its authority intact.
4. Keep the GPU fenced and report cleanup_pending/unresolved when emptiness or listener ownership cannot be proven.

## Proven completion gate

1. No reservation is regranted before verified owned job emptiness and listener closure.
2. Attached work settlement alone does not release the owner lease.
3. Unknown/inaccessible cleanup never becomes clean success; every terminal result retains correlated IDs and history.

## Outputs

1. terminal-state-change.diff
2. terminal-truth-results.json

## Evidence to submit

1. terminal-drain.diff
2. no-early-regrant.json
3. terminal-receipt-cases.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R8
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T6

## Shared resource locks

1. broker-source-writer
2. external:discovered-controller-or-gateway
3. gateway-source-writer

**Negative control:** Delay owned process exit after cancel and concurrently request another reservation; the new reservation is fenced until exact cleanup completes.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
