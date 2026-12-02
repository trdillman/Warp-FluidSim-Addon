# FSPT-024 — Bind display measurements to both age clocks

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-002](FSPT-002.md), [FSPT-021](FSPT-021.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. docs/fspt/SOLVER_COMPLETION_CLOCK.md
2. tests/acceptance/fspt_visibility_trace.py
3. tests/render/test_fspt_state_age.py
4. tests/render/test_fspt_visibility_trace.py

## Work steps

1. Map authoritative solver completion, publication, render completion, draw submission and external capture timestamps.
2. Verify state/image identity joins and document the actual observation boundary.
3. Use copied trace controls to detect reordered, missing, reused-frame and wrong-epoch joins.

## Proven completion gate

1. Publication-age expiry and solver-state freshness are separate fields with distinct clock origins.
2. No redraw counter, interpolated capture or repeated image is counted as a fresh solved state.
3. Unknown GPU completion/scan-out timing is not inferred from CPU callbacks.

## Outputs

1. display-clock-contract.json

## Evidence to submit

1. display-clock-contract.json
2. trace-join-controls.log
3. measurement-boundary.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
