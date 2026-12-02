# FSPT-114 — Qualify device selection and unavailable-device refusal

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Device/context transitions are a separate native lifetime boundary; truthful limited hardware scope is essential. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-061](FSPT-061.md), [FSPT-085](FSPT-085.md), [FSPT-103](FSPT-103.md), [FSPT-033](FSPT-033.md), [FSPT-028](FSPT-028.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_device_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise a supported device selection transition if the bound host offers one; always exercise explicit wrong/unavailable-device refusal with old work queued.
3. Record actual CUDA/graphics device identities and context ownership, preserving the mandatory CUDA requirement and current pins.
4. Return to the qualified device and verify safe drain/reacquisition without reusing old-context arrays or relabeling images.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. No CPU or other-renderer substitution is accepted after device selection failure.
2. Old-context geometry/images cannot be used under the selected new-device identity.
3. If the host has only one supported device, the report says so and claims refusal/recovery only, not multi-GPU switching.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify device selection and unavailable-device refusal implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-114/native-device-selection.json
2. artifacts/fspt-execution/FSPT-114/device-context-identities.json
3. artifacts/fspt-execution/FSPT-114/device-refusal-recovery.mp4
4. artifacts/fspt-execution/FSPT-114/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:device-selection
4. native:gpu

**Negative control:** Request a nonexistent device while an old-device image is ready; that image must not be reported as successfully rendered on the requested device.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
