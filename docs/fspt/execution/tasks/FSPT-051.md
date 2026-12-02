# FSPT-051 — Remove optional Waves host materialization without changing evolution

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This changes stateful surface computation and can affect all consumers, requiring FD implementation and review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-044](FSPT-044.md), [FSPT-045](FSPT-045.md), [FSPT-038](FSPT-038.md) |
| Advisory effort | [90, 180] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/surface.py
2. fluidSim_warp_blender51/sim/surface_waves.py
3. fluidSim_warp_blender51/sim/device_surface.py
4. fluidSim_warp_blender51/blender/fspt_device_bridge.py
5. tests/surface/test_surface_waves.py
6. tests/surface/test_surface_pipeline_ownership.py

## Work steps

1. Identify current wave extraction/readback dependencies and distinguish required evolution inputs from optional output arrays.
2. Implement a device-resident equivalent for the optional final-surface path while preserving the established wave state update order and mandatory host consumers.
3. Add matched-state controls for Waves off/on, paused reconstruction, native host already materialized and denied FSPT demand.

## Proven completion gate

1. The GPU route contains current final wave displacement rather than pre-wave extractor positions.
2. Removing optional host materialization does not skip or reseed wave evolution.
3. The host path remains active whenever the consumer-demand owner requires it.

## Outputs

1. Remove optional Waves host materialization without changing evolution implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-051/waves-device-path-controls.json
2. artifacts/fspt-execution/FSPT-051/readback-call-attribution.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_bridge.py
2. file:fluidSim_warp_blender51/sim/device_surface.py
3. file:fluidSim_warp_blender51/sim/surface.py
4. file:fluidSim_warp_blender51/sim/surface_waves.py
5. file:tests/surface/test_surface_pipeline_ownership.py
6. file:tests/surface/test_surface_waves.py
7. source:surface-pipeline

**Negative control:** Return undisplaced surface positions or skip a wave update while keeping generation numbers current; the output parity/invariant control must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
