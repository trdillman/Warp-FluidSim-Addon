# FSPT-029 — Repair the evidenced fixed-key defect

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-026](FSPT-026.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. tests/render/test_fspt_live_acceptance_contract.py

## Work steps

1. Add the smallest regression that fails for the demonstrated cause.
2. Fix the responsible shared owner without relaxing the fixed-key assertion or source provenance.
3. Run the causal and sibling controls with unchanged accepted-count and write-failure semantics.

## Proven completion gate

1. The cause-specific regression is red before the patch and green after.
2. Fixed camera, resolution and trace settings remain enforced.
3. Scene advancement, failure persistence and the affected sibling route remain correct.

## Outputs

1. key-repair.patch

## Evidence to submit

1. key-repair.patch
2. key-before.log
3. key-after.log
4. sibling-regression.log

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:tests/acceptance/blender_fspt_async_live_acceptance.py
3. file:tests/acceptance/blender_fspt_live_acceptance.py
4. file:tests/render/test_fspt_live_acceptance_contract.py

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
