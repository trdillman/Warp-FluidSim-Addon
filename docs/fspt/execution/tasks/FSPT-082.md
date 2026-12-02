# FSPT-082 — Bound pinned-host presentation transfers by display cadence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Presentation is a shared CUDA/graphics lifetime seam; frontier integration and FD review are appropriate. |
| Phase / milestones | M3/M4 / M3, M4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-076](FSPT-076.md) |
| Advisory effort | [65, 135] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/async_backend.py
2. fluidSim_warp_blender51/fspt/viewport.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. tests/render/test_fspt_async_backend.py
5. tests/render/test_fspt_engine_boundary.py

## Work steps

1. Extend the existing explicit pinned-host route so completed image transfers/uploads follow presentation cadence instead of every progressive sample.
2. Retain bounded transfer owners and persistent supported display resources with distinct render/copy/graphics retirement.
3. Add no-new-image draw, hidden view, delayed transfer, resized output and failed texture upload controls.

## Proven completion gate

1. Unchanged draws perform no full-image download, tracing or device-wide wait.
2. Same-size completed presentation reuses qualified display resources and never creates an unbounded pinned-host pool.
3. Transport preserves scene-linear data and the declared downstream color-management boundary.

## Outputs

1. Bound pinned-host presentation transfers by display cadence implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-082/pinned-presentation-controls.json
2. artifacts/fspt-execution/FSPT-082/presentation-transfer-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#gpu-lifetime-and-responsive-presentation
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#changing-topology-and-transport

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/async_backend.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_async_backend.py
5. file:tests/render/test_fspt_engine_boundary.py
6. source:blender-engine
7. source:image-transport

**Negative control:** Draw repeatedly without a new completed image; readback/upload/allocation counters must not advance.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
