# FSPT-221 — Freeze v2 receipt semantics and sufficient per-stage budgets

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Deadline and receipt semantics determine whether long native runs can be truthfully admitted. |
| Phase / milestones | Conditional gateway and native interop / LG0 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-218](FSPT-218.md), [FSPT-220](FSPT-220.md) |
| Advisory effort | [35, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Canonical session cap and broker policy; frozen FSPT 600-second soak.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Freeze queue, startup, execution and drain budgets separately; record acquisition 1–7200-second policy and any pre-dispatch cap reduction.
2. Set effective deadline to the earliest hard lease expiry, current TTL expiry and original session deadline; specify monotonic enforcement and wall-time audit fields.
3. Specify schema_version 2, mode, launch/attachment/broker/lease/process/principal/build/device identity and decimal-string FILETIME fields in the reviewed schema.
4. Calculate HOST/GEO and FSPT reservations independently; mark the observed 300-second session cap insufficient for a 600-second soak until a separately authorized supported budget exists.

## Proven completion gate

1. No FSPT soak is scheduled under a session/lease that cannot cover startup + at least 600 seconds execution + drain.
2. Renewal never extends the original effective deadline; tightening may shorten it.
3. Receipt semantic fields and terminal meanings are reviewed and machine-checkable without inventing unspecified deployed JSON keys.

## Outputs

1. v2-receipt-contract.json
2. gateway-budget-profiles.json

## Evidence to submit

1. v2-receipt-contract.json
2. budget-compatibility-cases.json
3. budget-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R7
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Budget compatibility gate

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-schema-writer

**Negative control:** Reject a 300-second FSPT soak reservation, a renewed deadline beyond the original bound, and numeric FILETIME encoding that loses precision.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
