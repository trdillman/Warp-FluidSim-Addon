# FSPT-044 — Preserve stateful surface evolution under demand gating

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Separating materialization from state evolution is a shared-path correctness problem requiring FD review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-040](FSPT-040.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/surface.py
2. fluidSim_warp_blender51/sim/surface_waves.py
3. fluidSim_warp_blender51/blender/output_publication.py
4. fluidSim_warp_blender51/blender/cache_bake.py
5. tests/surface/test_surface_pipeline_ownership.py
6. tests/surface/test_surface_waves.py
7. tests/cache_io/test_frame_output.py

## Work steps

1. Separate deferrable output materialization from existing stateful SDF, Sheet Detail, Waves and whitewater dependencies at their current owners.
2. Add controls for FSPT disabled, active, saturated and unsubscribed states using identical authoritative inputs.
3. Retain Production Cache Bake bypass and native-output obligations, repairing only discovered gating violations.

## Proven completion gate

1. Solver/stateful surface update counts and declared numerical invariants remain identical for matched states.
2. Production Cache Bake does not call FSPT capture, depend on FSPT demand or lose authoritative channels.
3. Only optional output materialization is skipped.

## Outputs

1. Preserve stateful surface evolution under demand gating implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-044/stateful-demand-controls.json
2. artifacts/fspt-execution/FSPT-044/bake-owner-call-trace.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/cache_bake.py
2. file:fluidSim_warp_blender51/blender/output_publication.py
3. file:fluidSim_warp_blender51/sim/surface.py
4. file:fluidSim_warp_blender51/sim/surface_waves.py
5. file:tests/cache_io/test_frame_output.py
6. file:tests/surface/test_surface_pipeline_ownership.py
7. file:tests/surface/test_surface_waves.py
8. source:output-publication
9. source:surface-pipeline

**Negative control:** Deliberately classify a stateful wave/detail update as optional in the control adapter; the invariant/call-path assertion must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
