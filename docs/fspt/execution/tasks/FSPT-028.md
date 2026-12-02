# FSPT-028 — Validate the Live crash repair in the exact fresh package

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-025](FSPT-025.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tools/release/install_local.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Build the exact reviewed repair using the existing packager and inspect source/archive parity.
2. Install into a fresh private profile and repeat the original failing stimulus with loaded-source checks.
3. Retain uninstall and clean ownership retirement separately from the Live result.

## Proven completion gate

1. Installed bytes and loaded modules match the repaired candidate.
2. The original Live failure and its sibling control are verified through the installed public workflow.
3. The independent review can close only this Live failure, not KEY-001 or full production.

## Outputs

1. installed-crash-repair.json

## Evidence to submit

1. installed-crash-repair.json
2. package-parity.json
3. loaded-source.json
4. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
