# FSPT-223 — Implement redacted single-use scoped grant minting

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cryptographic grant encoding is bounded work once authority semantics are frozen. |
| Phase / milestones | Conditional gateway and native interop / LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-218](FSPT-218.md), [FSPT-220](FSPT-220.md), [FSPT-221](FSPT-221.md) |
| Advisory effort | [50, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Authenticated original owner, eligible lease policy and descriptor contract.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Test eligible/ineligible lease states and authenticated owner/delegate scope before implementing the grant boundary.
2. Mint an opaque 256-bit grant encoded as 43 unpadded base64url characters; retain only its hash in durable records.
3. Bind epoch, lease, host/GPU, delegate, launch ID and descriptor; cap claim expiry to 60 seconds and lease expiry.
4. Audit structured logs, errors, configuration, child environment and commands for secret leakage.

## Proven completion gate

1. Only the authenticated original owner can mint a grant for an unused eligible exclusive lease.
2. Grant entropy/encoding and expiry satisfy the frozen contract.
3. Secret grant bytes never appear in retained logs/config/environment/commands; owner rights remain unchanged.

## Outputs

1. grant-service-change.diff
2. grant-host-results.json

## Evidence to submit

1. grant-service.diff
2. grant-scope-expiry.json
3. redaction-audit.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R2
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R3
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T2

## Shared resource locks

1. broker-source-writer
2. external:discovered-controller-or-gateway

**Negative control:** Attempt minting for suspended, contaminated, used, wrong-owner and expired leases; all reject without issuing a usable grant.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
