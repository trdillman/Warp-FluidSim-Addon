# FSPT-061 — Quarantine failed copies, builds and retirement fences

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Asynchronous errors and hidden owner lifetimes need FD reasoning and review. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-060](FSPT-060.md), [FSPT-048](FSPT-048.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/surface_pool.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/viewport_backend.py
4. fluidSim_warp_blender51/sim/device_surface.py
5. tests/render/test_fspt_runtime_broker_recovery.py
6. tests/render/test_fspt_stream_retirement.py

## Work steps

1. Extend existing checked failure paths to new geometry/shading channels and candidate build transactions.
2. Keep uncertain device/context resources retained and stop further affected submissions until the established drain/recovery path proves safety.
3. Inject copy, allocation, build, record/query/wait fence and simulated device-loss failures after actual owner acquisition.

## Proven completion gate

1. A failed candidate never replaces the last eligible accepted scene.
2. Unknown retirement cannot be converted into free capacity or false clean shutdown.
3. Errors remain renderer diagnostics and do not corrupt mandatory native output ownership.

## Outputs

1. Quarantine failed copies, builds and retirement fences implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-061/failure-quarantine-controls.json
2. artifacts/fspt-execution/FSPT-061/retained-allocation-ledger.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_backend.py
2. file:fluidSim_warp_blender51/fspt/surface_pool.py
3. file:fluidSim_warp_blender51/fspt/viewport_backend.py
4. file:fluidSim_warp_blender51/sim/device_surface.py
5. file:tests/render/test_fspt_runtime_broker_recovery.py
6. file:tests/render/test_fspt_stream_retirement.py
7. source:backend-lifetime
8. source:surface-pool

**Negative control:** Fail event recording after dispatch, clear exception tracebacks, and force garbage collection; explicit owner retention must still prevent release.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
