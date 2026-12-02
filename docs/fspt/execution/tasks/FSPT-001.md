# FSPT-001 — Bind the source candidates and current work owners

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OR — Open-weight, economical, low-to-medium reasoning; latency tolerant |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Exact inventory and evidence matching; no independent architecture decision. |
| Phase / milestones | P3 / M5, M7 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | None |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. AGENTS.md
2. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md

## Work steps

1. Read actual branch heads, dirty status and existing owner records without resetting them.
2. Record a8e92f05 diagnostic source, historical c042026 product and exact package separately; identify the nominated development candidate.
3. Map owned checkout, file writers and evidence root; identify any concurrent work before assigning files.

## Proven completion gate

1. Every candidate has full SHA, worktree, branch and dirty-state record; no historical pass is reassigned.
2. P0/M0 and the 24-state reference remain historical accepted baselines; no completed implementation is scheduled again.
3. The nominated candidate and ownership map have no unresolved conflicting writer.

## Outputs

1. candidate-binding.json

## Evidence to submit

1. candidate-binding.json
2. git-head-and-status.txt
3. ownership-map.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Compare at least one known historical package/source mismatch and label it as a different candidate, not a failed current build.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
