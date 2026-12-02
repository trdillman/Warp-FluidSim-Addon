# FSPT-026 — Demonstrate the key-mismatch mechanism and shared scope

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-023](FSPT-023.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. fluidSim_warp_blender51/fspt/contracts.py

## Work steps

1. Use the actual rejected field and state to trace the deepest shared producer/consumer owner.
2. Compare one affected sibling or contrasting path and identify activation conditions.
3. Produce a causal reproducer; if no mismatch was captured, stop with the specific evidence gap.

## Proven completion gate

1. A demonstrated mechanism explains the fixed-key violation, not just a possible window/camera change.
2. Caller tracing and one sibling/contrasting path support the claimed defect scope.
3. A later pass or deliberately injected unrelated mismatch cannot close the historical incident.

## Outputs

1. key-cause.md

## Evidence to submit

1. key-cause.md
2. key-caller-map.json
3. causal-reproducer.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
