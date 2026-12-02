# FSPT-006 — Reserve an evidence directory and preserve original trials

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OR — Open-weight, economical, low-to-medium reasoning; latency tolerant |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Exact inventory and evidence matching; no independent architecture decision. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-003](FSPT-003.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. docs/RELEASING.md
2. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Run the existing task-start storage/ownership procedure for the bounded next work package.
2. Index original failed trials, completed journals and canonical images without moving or rewriting them.
3. Create a unique attempt directory and retention record for new evidence.

## Proven completion gate

1. All original evidence referenced by the task remains present with stable hashes.
2. The new attempt directory is unique, attributable and covered by the established storage hook.
3. No automatic cleanup or accepted-outcome overwrite is introduced.

## Outputs

1. storage-start.txt

## Evidence to submit

1. storage-start.txt
2. retention-index.json
3. attempt-ownership.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** An existing attempt name must not be reused or overwritten.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
