# FSPT-030 — Identify the first evidenced presentation bottleneck

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-027](FSPT-027.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/fspt/viewport.py
3. fluidSim_warp_blender51/fspt/scheduler.py
4. tests/acceptance/fspt_visibility_trace.py

## Work steps

1. Join blank/visible intervals to eligibility, audit, capture and scheduling events.
2. Trace the earliest blocking owner and its production callers.
3. Define one reproducing control and one affected sibling/contrast before proposing a repair.

## Proven completion gate

1. The proposed bottleneck is supported by timed evidence and a meaningful contrast.
2. Correlation alone is labeled unproven and cannot pass as causal diagnosis.
3. The intended correction preserves the 250 ms retention guard and authoritative solver ownership.

## Outputs

1. presentation-cause.md

## Evidence to submit

1. presentation-cause.md
2. interval-attribution.json
3. presentation-reproducer.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
