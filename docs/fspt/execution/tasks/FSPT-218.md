# FSPT-218 — Freeze closed acquire/attach shapes and canonical descriptor digest

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Mode separation and descriptor canonicalization define a security and idempotency boundary. |
| Phase / milestones | Conditional gateway and native interop / LG0 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-214](FSPT-214.md) |
| Advisory effort | [40, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Exact advertised schema and source manifest from FSPT-214.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Specify the closed gpu_lease union, qualification launch_request_id placement, ordinary omitted-mode behavior and exact rejection reasons.
2. Freeze canonical digest inputs for executable/build, normalized paths, private profile, backend, bootstrap, dependencies, options, resource limits and auto-port policy.
3. Publish normalization examples, including equivalent path forms and changed executable/profile/dependency pins, using the discovered implementation interfaces.
4. Obtain independent schema review before changing consumers; record undefined semantic keys as unresolved rather than fabricating deployed names.

## Proven completion gate

1. Valid acquire and attach descriptors are disjoint; unknown fields, mixed modes and competing attach top-level IDs reject.
2. Equivalent normalized descriptors produce the same digest; any semantically relevant pin changes it.
3. Ordinary launch with gpu_lease omitted retains its established behavior.

## Outputs

1. gateway-v2-schema.json
2. descriptor-canonicalization-cases.json

## Evidence to submit

1. reviewed-v2-schema.json
2. descriptor-vector-results.json
3. independent-schema-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R1
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R3
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T1

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-schema-writer

**Negative control:** Mutate one bound descriptor field at a time and supply mixed mode/ID shapes; each rejects or changes digest for the intended reason.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
