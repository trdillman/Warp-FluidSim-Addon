# FSPT-220 — Freeze authenticated owner and delegate authority boundaries

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Owner/delegate authority cannot be inferred from session labels or machine-local access. |
| Phase / milestones | Conditional gateway and native interop / LG0, LG2 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-214](FSPT-214.md), [FSPT-218](FSPT-218.md) |
| Advisory effort | [35, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Discovered principal/authentication mechanism and broker ownership model.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Identify the actual authenticated principal carried through grant mint, claim, status, execute, cancel, renewal and release.
2. Define eligible dedicated active unsuspended uncontaminated exclusive leases with no prior work/claim and exact delegate/epoch/host/GPU/launch/digest binding.
3. Specify original-owner renewal/release rights and delegate launch rights without treating labels, loopback or legacy machine tokens as owner identity.
4. Review cross-principal denial cases and audit identifiers with the gateway/broker owner.

## Proven completion gate

1. Every privileged operation derives authority from authenticated identity at the actual boundary.
2. Delegate claims cannot acquire owner renewal/release authority.
3. Unavailable authentication is an explicit blocker to v2 attachment.

## Outputs

1. principal-authority-contract.json
2. authority-negative-cases.json

## Evidence to submit

1. principal-authority-contract.json
2. authority-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R2
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R6
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T2

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-schema-writer

**Negative control:** Present a correct label/token from the wrong principal; mint, status, execute and cancel fail for authority rather than a setup error.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
