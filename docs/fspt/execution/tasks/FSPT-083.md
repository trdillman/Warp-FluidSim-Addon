# FSPT-083 — Probe a supported shared-RGBA graphics boundary

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This is a separate native feasibility question; historical OpenGL upload evidence proves no shared handle. |
| Phase / milestones | M4 / M4 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [75, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A supported shared-RGBA transport candidate exists on the actual selected Blender graphics backend and is explicitly selected for conditional qualification.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_p0_runtime_acceptance.py
2. fluidSim_warp_blender51/blender/sdk_interop.py
3. PROPOSED:tests/acceptance/blender_fspt_shared_image_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Inspect and execute only the selected supported public/native graphics capability on the actual Blender build/backend; record handle type, format, adapter matching and fence primitives.
3. Transfer a generated numeric RGBA diagnostic surface with exact color/alpha content independently of geometry or particle-position transport.
4. Record a supported-route feasibility result or precise absence/blocker and keep pinned-host presentation available.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. A passing result uses actual supported RGBA sharing, not a positions texture or an inferred GPUTexture handle.
2. CUDA and graphics adapter/device identities match and fence direction/ownership is explicit.
3. Required new gateway/admission/Vulkan mode qualification is supplied first if this candidate uses such a mode; the established fallback remains independent.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Probe a supported shared-RGBA graphics boundary implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-083/shared-rgba-capability.json
2. artifacts/fspt-execution/FSPT-083/handle-format-device-manifest.json
3. artifacts/fspt-execution/FSPT-083/numeric-rgba-readback.npz
4. artifacts/fspt-execution/FSPT-083/probe-original.png
5. artifacts/fspt-execution/FSPT-083/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#changing-topology-and-transport
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#presentation-and-faults

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:shared-rgba-probe

**Negative control:** Provide a position-format texture or wrong-adapter handle; the probe must reject it before presentation.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
