# FSPT-032 — Repair that presentation bottleneck without stale output

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-030](FSPT-030.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/fspt/viewport.py
3. fluidSim_warp_blender51/fspt/scheduler.py
4. tests/render/test_fspt_viewport.py
5. tests/render/test_fspt_state_age.py
6. tests/render/test_fspt_idle_view_lifecycle.py

## Work steps

1. Add a regression reproducing the evidenced scheduling/capture/presentation delay.
2. Apply the smallest correction in the responsible owner with no background Blender-object access.
3. Verify expiry, wrong-epoch/route, idle suppression and sibling behavior still reject or pass correctly.

## Proven completion gate

1. The causal regression changes from failed to passed at the same age/settings contract.
2. Expired or incompatible pixels remain ineligible and draws never step the solver.
3. Idle and lifecycle controls pass; the patch does not hide latency by changing image labels or quality.

## Outputs

1. presentation-repair.patch

## Evidence to submit

1. presentation-repair.patch
2. presentation-before.log
3. presentation-after.log
4. age-and-idle-regressions.log

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/scheduler.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_idle_view_lifecycle.py
5. file:tests/render/test_fspt_state_age.py
6. file:tests/render/test_fspt_viewport.py

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
