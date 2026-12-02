# FSPT-258 — Independently accept the v2 attachment integration boundary

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Attachment adds owner preservation and one-use grant semantics beyond acquisition. |
| Phase / milestones | Conditional gateway and native interop / LG3 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-225](FSPT-225.md), [FSPT-241](FSPT-241.md), [FSPT-244](FSPT-244.md), [FSPT-247](FSPT-247.md), [FSPT-250](FSPT-250.md), [FSPT-253](FSPT-253.md), [FSPT-256](FSPT-256.md), [FSPT-239](FSPT-239.md) |
| Advisory effort | [45, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Authenticated existing-lease attachment is selected for native qualification.

## Inputs

1. Immutable attachment candidate and mode-specific inert Windows records, including actual claim races.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Review grant authentication, atomic single-use claim, descriptor binding and zero-acquisition code paths independently.
2. Require attachment-specific instances of response loss, post-claim epoch/TTL changes, owner release, restart/reaper and uncertain cleanup controls.
3. Verify original-owner renewal/release, attachment settlement and durable ID reconciliation after grant expiry.
4. Record an attachment-only verdict with exact candidate/schema/verifier pins.

## Proven completion gate

1. Every required attachment case passes actual gateway/broker integration and the real owned inert Windows job.
2. Acquisition count is zero in success, retry and failure paths; no fallback exists.
3. No unresolved critical/high authority or terminal-state defect remains.

## Outputs

1. lg3-attach-review.json

## Evidence to submit

1. lg3-attach-review.json
2. attach-requirement-coverage.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG2
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG3
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T2
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T3
5. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T6

## Shared resource locks

1. independent-gateway-review

**Negative control:** Replace an attachment terminal receipt with an acquisition receipt or omit the owner-lease retention result; review rejects the matrix.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
