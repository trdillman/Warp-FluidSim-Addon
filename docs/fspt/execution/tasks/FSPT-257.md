# FSPT-257 — Independently accept the v2 acquisition integration boundary

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A reviewer independent of implementation must adjudicate security/lifecycle evidence. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-238](FSPT-238.md), [FSPT-242](FSPT-242.md), [FSPT-245](FSPT-245.md), [FSPT-248](FSPT-248.md), [FSPT-251](FSPT-251.md), [FSPT-254](FSPT-254.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Authenticated v2 exclusive acquisition is selected for native qualification.

## Inputs

1. Immutable acquisition candidate, schema, verifier and real inert Windows evidence.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Recompute identity and receipt hashes and inspect actual code paths for exactly one acquisition and durable launch reconciliation.
2. Audit every acquisition-relevant LG-T1–LG-T7 positive/negative result and real process containment/recovery record.
3. Reject missing, duplicate, altered, no-sample, skipped or inconclusive required results.
4. Record an acquisition-only verdict and reviewed candidate pins; attachment status remains independent.

## Proven completion gate

1. Every required acquisition control passes through the actual integration and real inert Windows boundary.
2. No unresolved critical/high authority, lifecycle or evidence defect remains.
3. The verdict does not depend on an attachment implementation or claim attachment qualification.

## Outputs

1. lg3-acquire-review.json

## Evidence to submit

1. lg3-acquire-review.json
2. acquire-requirement-coverage.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG3
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain

## Shared resource locks

1. independent-gateway-review

**Negative control:** Remove one terminal/readiness/epoch negative result from a copy of the evidence set; acceptance becomes incomplete/failed.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
