# FSPT-019 — Demonstrate the Live failure mechanism and affected scope

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-016](FSPT-016.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. fluidSim_warp_blender51/fspt/viewport.py

## Work steps

1. Trace the observed failing stack/event sequence to the deepest shared owner and all relevant callers.
2. Select one evidence-supported counterfactual and one sibling/contrasting route.
3. Demonstrate how the same mechanism predicts both the failure and contrast; otherwise mark blocked.

## Proven completion gate

1. One observed mechanism explains the owned Live failure with causal evidence.
2. Affected lanes and activation conditions are named; one-off versus shared-path scope is justified.
3. Unexplained disappearance or a new generic pass cannot satisfy this task.

## Outputs

1. live-cause.md

## Evidence to submit

1. live-cause.md
2. caller-map.json
3. counterfactual-receipts.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** The contrasting path must preserve all relevant inputs except the tested causal factor.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
