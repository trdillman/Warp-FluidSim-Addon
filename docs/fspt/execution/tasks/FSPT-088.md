# FSPT-088 — Own RTX shader tables and launch parameters through completion

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native argument lifetimes often outlive Python calls, requiring FD implementation/review. |
| Phase / milestones | M4 / M4 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-084](FSPT-084.md), [FSPT-068](FSPT-068.md), [FSPT-075](FSPT-075.md) |
| Advisory effort | [80, 165] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:fluidSim_warp_blender51/fspt/native_backend.py
2. PROPOSED:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
3. PROPOSED:fluidSim_warp_blender51/fspt/native/fspt_optix_kernels.cu
4. tests/render/test_fspt_stream_retirement.py

## Work steps

1. Implement the reviewed immutable launch/shader-table data from accepted geometry/material/camera state.
2. Retain host upload staging, device tables and launch parameters through every native copy/dispatch completion.
3. Add delayed dispatch, table resize, partial upload, cancellation and failed-event controls with explicit owner tracing.

## Proven completion gate

1. No launch parameter or table references mutable Blender state or an unretained temporary allocation.
2. Submitted source/geometry/material identity remains unchanged through completion.
3. Resize/failure never reuses or releases still-read launch data.

## Outputs

1. Own RTX shader tables and launch parameters through completion implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-088/rtx-launch-lifetime-controls.json
2. artifacts/fspt-execution/FSPT-088/launch-layout-manifest.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
2. file:fluidSim_warp_blender51/fspt/native/fspt_optix_kernels.cu
3. file:fluidSim_warp_blender51/fspt/native_backend.py
4. file:tests/render/test_fspt_stream_retirement.py
5. source:rtx-adapter

**Negative control:** Drop every external reference after enqueue and fail the completion event; the adapter must retain all launch/table owners explicitly.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
