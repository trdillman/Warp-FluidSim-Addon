# FSPT-099 — Retire inactive consumers and eliminate recurring idle work

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This extends an implemented lifecycle rather than replacing it; frontier integration with FD review is sufficient. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-040](FSPT-040.md), [FSPT-060](FSPT-060.md), [FSPT-098](FSPT-098.md) |
| Advisory effort | [55, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/fspt/viewport.py
4. fluidSim_warp_blender51/fspt/viewport_backend.py
5. tests/render/test_fspt_idle_view_lifecycle.py
6. tests/render/test_fspt_orphan_lifecycle.py

## Work steps

1. Extend existing hidden/closed/orphaned view retirement to all new channels, assets, timers, waiters and transport owners.
2. Stop recurring capture/submission/idle polling when no active consumer remains while allowing bounded outstanding owned cleanup.
3. Add hide/show, last-view-close, stale RNA owner, scene delete and resubscribe controls.

## Proven completion gate

1. After bounded cleanup, no active consumer yields zero recurring FSPT capture, tracing or polling.
2. Required native outputs remain active independently.
3. Resubscription obtains current source/capability identity rather than reviving a retired pointer.

## Outputs

1. Retire inactive consumers and eliminate recurring idle work implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-099/idle-demand-retirement-controls.json
2. artifacts/fspt-execution/FSPT-099/post-retirement-work-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:fluidSim_warp_blender51/fspt/viewport_backend.py
5. file:tests/render/test_fspt_idle_view_lifecycle.py
6. file:tests/render/test_fspt_orphan_lifecycle.py
7. source:blender-engine
8. source:viewport-lifecycle

**Negative control:** Remove the last view while a retired reader remains; cleanup may continue only for owned retirement and must cease after it completes.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
