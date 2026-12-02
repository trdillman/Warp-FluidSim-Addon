# FSPT-237 — Bind sampled isolation and v2 receipts to the owned process tree

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Receipt integrity must report observation coverage rather than infer perfect isolation. |
| Phase / milestones | Conditional gateway and native interop / LG0, LG3 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-221](FSPT-221.md), [FSPT-229](FSPT-229.md), [FSPT-235](FSPT-235.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Existing observer source and exact job/process identities; independently reviewed receipt contract.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Scope sampling to the verified managed job/tree and actual host/GPU; record sample times, gaps and foreign-work events.
2. Join launch, pre-dispatch, execution, completion and terminal records using immutable IDs and v2 attestation.
3. Reject no-sample, missing-history, reused/offloaded, wrong-device and altered-receipt qualification inputs.
4. Retain observation limitations explicitly; zero observed events is a bounded sampled claim, never proof of continuous hardware isolation.

## Proven completion gate

1. Every v2 receipt has the required source/runtime/device/process identity and truthful reused_existing false observation.
2. No-sample or incomplete history cannot pass isolation qualification.
3. FILETIME values retain exact decimal-string precision and grant secrets remain redacted.

## Outputs

1. observer-binding-change.diff
2. receipt-integrity-results.json

## Evidence to submit

1. observer-binding.diff
2. coverage-gap-report.json
3. receipt-tamper-results.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R7
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R8
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T7

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-observer-writer

**Negative control:** Remove all samples while keeping foreign-event count zero, then alter a process identity; both receipts reject.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
