# FSPT-009 — Separate the Live and uninstall failure evidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-007](FSPT-007.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201
2. tests/acceptance/blender_fspt_live_acceptance.py
3. tests/acceptance/blender_fspt_async_live_acceptance.py

## Work steps

1. Read original 13-state Live report, launcher receipts, 551-event prefix and separate uninstall crash record.
2. Build a process/time/phase table with executable, PID and creation identity.
3. Identify exactly which exit statuses and stacks were sampled and which were not.

## Proven completion gate

1. 0xC0000409 is attributed only to its observed Live launcher chain.
2. The return-11/frida-agent.dll stack is attributed to uninstall and not claimed as the Live cause.
3. Missing native exit/stack and missing journal tail remain explicit gaps.

## Outputs

1. failure-attribution.md

## Evidence to submit

1. failure-attribution.md
2. phase-process-table.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Demonstrate that substituting the uninstall PID/stack for Live breaks the recorded phase/time binding.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
