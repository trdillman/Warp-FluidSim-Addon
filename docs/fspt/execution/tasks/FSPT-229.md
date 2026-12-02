# FSPT-229 — Bind readiness to exact listener, profile and bootstrap identity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Readiness needs integration evidence tied to the managed process, not merely an open port. |
| Phase / milestones | Conditional gateway and native interop / LG1, LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-226](FSPT-226.md), [FSPT-221](FSPT-221.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Frozen descriptor, observed listener ownership API and child bootstrap pins.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Test foreign/old listener, wrong port/profile/bootstrap, changed executable/dependency and incomplete startup cases.
2. Resolve readiness only after exact listener PID/creation FILETIME, port and private-profile/bootstrap identity match the owned attempt.
3. Recheck executable/build/dependency/device pins before allowing the first dispatch.
4. Retain the readiness evidence and failure stage in the same durable attempt without a second launch.

## Proven completion gate

1. An open listener alone never satisfies readiness.
2. Every accepted readiness receipt joins the exact contained process and frozen descriptor pins.
3. Readiness failure consumes the attempt and proceeds to owned drain, not relaunch.

## Outputs

1. readiness-binding-change.diff
2. readiness-host-results.json

## Evidence to submit

1. readiness.diff
2. listener-binding-results.json
3. readiness-receipts.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R3
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T4

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-source-writer

**Negative control:** Place an unrelated listener on the expected port; readiness fails for owner mismatch and the foreign listener is untouched.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
