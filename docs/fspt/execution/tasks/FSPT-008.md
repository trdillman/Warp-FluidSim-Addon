# FSPT-008 — Prove a real viewport-size negative control was injected

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-005](FSPT-005.md), [FSPT-006](FSPT-006.md), [FSPT-004](FSPT-004.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_live_acceptance.py
2. tests/acceptance/blender_fspt_live_acceptance.py
3. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Use a disposable GUI arrangement where the actual render region can change; do not depend on resizing a maximized outer window.
2. Record before/after actual viewport dimensions and the submitted fixed-key tail.
3. Trigger the expected rejection and retain both keys and original output.

## Proven completion gate

1. The forbidden dimension change actually reaches the rendered request.
2. The verifier rejects the intended fixed-field mismatch and saves the rejected row.
3. Failure to change the viewport is NOT_INJECTED and cannot pass.

## Outputs

1. native-size-control.json

## Evidence to submit

1. native-size-control.json
2. rejected-key.json
3. before.png
4. after.png
5. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
