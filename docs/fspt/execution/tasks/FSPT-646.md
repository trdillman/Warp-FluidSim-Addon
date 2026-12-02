# FSPT-646 — Prepare verified limitations, installation and rollback notes in the existing records

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The final handoff must state tested scope without creating a competing milestone tracker. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | [FSPT-643](FSPT-643.md), [FSPT-644](FSPT-644.md) |
| Advisory effort | [35, 80] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Sealed technical evidence, supported matrix, known limitations and tested installation/removal/recovery procedures.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. docs/fspt/EXPERIMENTAL_QUICKSTART.md
3. docs/RELEASING.md
4. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md

## Work steps

1. Update the existing repository status/quickstart/release notes with exact tested capability/platform/profile scope and reproducible supported commands.
2. Record known limitations, failure history, installation/upgrade/removal and rollback/recovery steps backed by actual accepted evidence.
3. Prepare updates for the existing M/LG milestone authority and existing draft PR with durable links; atomic task status remains subordinate, not a second milestone ledger.
4. State technical qualification separately from Tyler’s primary-branch merge/release decision and preserve experimental status until that decision is actually made.

## Proven completion gate

1. Every readiness/limitation statement is scoped to sealed evidence and carries the exact candidate/package where needed.
2. No missing required capability is relabeled an accepted limitation and no historical failed attempt disappears.
3. Docs/PR drafts authorize no merge, release, runtime upgrade or architecture/scope change.

## Outputs

1. release-handoff-documentation.diff
2. existing-ledger-update-draft.md
3. draft-pr-update.md

## Evidence to submit

1. release-handoff-documentation.diff
2. existing-ledger-update-draft.md
3. draft-pr-update.md
4. documentation-claim-audit.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance; Parallel agents and handoffs
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness; Next reviewable checkpoints
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7

## Shared resource locks

1. existing-status-docs-writer

**Negative control:** Search the proposed docs for unsupported universal realtime/Linux/gateway claims; any claim without its required matrix row blocks documentation acceptance.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
