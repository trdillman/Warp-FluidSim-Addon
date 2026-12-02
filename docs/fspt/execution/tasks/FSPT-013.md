# FSPT-013 — Bind the separate uninstall failure and injected modules

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-009](FSPT-009.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tools/release/install_local.py
2. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Read the uninstall command, native process identity, crash file and loaded-module records.
2. Map owned instrumentation and its shared callers without disabling the global gate or foreign tools.
3. Define one normal-control comparison that isolates a supported, owned factor.

## Proven completion gate

1. Return 11 and the access-violation stack are bound to uninstall only.
2. Presence of frida-agent.dll is recorded as evidence, not automatically declared the root cause.
3. The proposed controlled comparison stays within existing access/ownership policy.

## Outputs

1. uninstall-scope.md

## Evidence to submit

1. uninstall-scope.md
2. uninstall-module-map.json
3. uninstall-comparison-plan.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
