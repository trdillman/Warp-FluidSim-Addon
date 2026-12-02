# FSPT-214 — Refresh gateway source, canonical schema and retained v1 evidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Reconcile contradictory summaries against exact source and retained receipts without inventing deployment facts. |
| Phase / milestones | Conditional gateway and native interop / LG0 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-001](FSPT-001.md) |
| Advisory effort | [25, 50] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Supplied newer dedicated LG evidence table; historical direct-v1 HOST fa1936a4 and GEO 7babb4dd are different candidates.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md

## Work steps

1. Recover canonical Windows tools/list through the existing authorized read path; record exact schema bytes/hash separately from stale connector metadata.
2. Locate gateway, deployed broker, SDK, launch/supervisor, observer and integration-test repositories; record owners, exact revision, dirty-file hashes and deployment hashes without editing or reloading them.
3. Index retained HOST/GEO terminal records and originals; preserve their different source/wheel identities and bounded direct-v1 scope.
4. Record the exact discovered file paths and supported invocations required by each later task; leave absent paths explicitly unresolved.

## Proven completion gate

1. Every discovered source/deployment/schema fact has a raw locator and hash; no guessed gateway path or API is treated as deployed.
2. HOST 3→0→3 and GEO 11/11 are retained as bounded historical direct-v1 evidence, not reported as missing or v2-qualified.
3. Unresolved gateway discovery does not block the established CUDA/evaluated diagnostic lane.

## Outputs

1. gateway-source-manifest.json
2. gateway-v1-evidence-scope.json

## Evidence to submit

1. tools-list.raw.json
2. gateway-source-manifest.json
3. gateway-v1-evidence-scope.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Evidence status and qualification boundary
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG0

## Shared resource locks

1. gateway-source-read

**Negative control:** N/A — read-only inventory; discrepancy checks against original hashes are its rejection mechanism.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
