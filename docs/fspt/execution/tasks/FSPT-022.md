# FSPT-022 — Repair the demonstrated Live failure at its owner

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-019](FSPT-019.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. fluidSim_warp_blender51/fspt/viewport.py
4. tests/render/test_fspt_failures.py

## Work steps

1. Add the smallest failing regression that reaches the demonstrated mechanism.
2. Repair the shared owner within the accepted lifecycle contract; preserve unrelated failures and loaded-build checks.
3. Run the targeted regression and affected sibling controls, retaining before/after proof.

## Proven completion gate

1. Regression fails for the original mechanism before the change and passes afterward.
2. Sibling path and error/cleanup behavior remain correct; no timeout/guard weakening hides the defect.
3. Changed file ownership and exact candidate are reviewable.

## Outputs

1. live-repair.patch

## Evidence to submit

1. live-repair.patch
2. regression-before.log
3. regression-after.log
4. sibling-controls.log

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. external:discovered-controller-or-gateway
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_failures.py

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
