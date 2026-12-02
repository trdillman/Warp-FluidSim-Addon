# FSPT-241 — Run attachment authority, grant-expiry and secret controls

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Authority failure tests require causal denial across the deployed integration boundary. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-225](FSPT-225.md), [FSPT-234](FSPT-234.md), [FSPT-237](FSPT-237.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Authenticated existing-lease attachment is selected for implementation or qualification.

## Inputs

1. Actual isolated grant/gateway/broker integration and multiple authenticated principals.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Exercise wrong owner/delegate/epoch/lease/host/GPU/launch/digest and ineligible lease states through the grant/claim service.
2. Test expired grants for new claims and identical recorded-attempt retrieval after grant expiry.
3. Exercise cross-principal status/execute/cancel and original-owner renewal/release rights.
4. Inspect raw retained logs, commands, child environment and configuration for leaked grant material.

## Proven completion gate

1. Every wrong scope rejects for its specific authority/digest/expiry reason.
2. Same-attempt retry after grant expiry retrieves history without a new claim or acquisition.
3. Delegate cannot inherit owner renewal/release; secret leakage count is zero.

## Outputs

1. attachment-authority-integration.json

## Evidence to submit

1. attachment-authority-integration.json
2. redacted-auth-audit.json
3. grant-leak-scan.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T2
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R2
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R3

## Shared resource locks

1. isolated-gateway-integration

**Negative control:** Use a valid 43-character grant with a wrong authenticated delegate and correct label; claim rejects for identity.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
