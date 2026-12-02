# FSPT-090 — Connect bounded RTX tracing to the shared renderer contract

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The first native tracing integration is FD-level; appearance remains a separate lane. |
| Phase / milestones | M4/M5 / M4, M5 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-087](FSPT-087.md), [FSPT-088](FSPT-088.md) |
| Advisory effort | [100, 220] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:fluidSim_warp_blender51/fspt/native_backend.py
2. PROPOSED:fluidSim_warp_blender51/fspt/native/fspt_optix_kernels.cu
3. fluidSim_warp_blender51/fspt/viewport_backend.py
4. fluidSim_warp_blender51/fspt/scheduler.py
5. fluidSim_warp_blender51/fspt/contracts.py
6. tests/render/test_fspt_backend_boundary.py

## Work steps

1. Implement diagnostic supported-shader tracing through the reviewed adapter with the same sample/path-cap, camera and immutable completion contract.
2. Use the existing device arbiter, checked completion/retirement and bounded output storage; record native backend identity explicitly.
3. Add material mapping, path-cap, wrong-device, failed-dispatch and software-fallback selection controls.

## Proven completion gate

1. RTX submits no more than one trace quantum per device and preserves the shared source/scene contract.
2. Supported diagnostic outputs and sample accounting are comparable to the reference without lowering quality.
3. Missing unsupported content fails visibly; full appearance support is not inferred from the diagnostic adapter.

## Outputs

1. Connect bounded RTX tracing to the shared renderer contract implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-090/rtx-render-contract-controls.json
2. artifacts/fspt-execution/FSPT-090/backend-selection-record.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/contracts.py
2. file:fluidSim_warp_blender51/fspt/native/fspt_optix_kernels.cu
3. file:fluidSim_warp_blender51/fspt/native_backend.py
4. file:fluidSim_warp_blender51/fspt/scheduler.py
5. file:fluidSim_warp_blender51/fspt/viewport_backend.py
6. file:tests/render/test_fspt_backend_boundary.py
7. source:device-arbiter
8. source:rtx-adapter

**Negative control:** Alter bounce/sample accounting or backend identity while returning plausible pixels; the shared contract checks reject the result.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
