# FSPT-089 — Qualify shared-RGBA color, fences, resize and teardown

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Only actual graphics execution can qualify shared image synchronization and visible correctness. |
| Phase / milestones | M4 / M4 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-086](FSPT-086.md), [FSPT-085](FSPT-085.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [85, 170] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A supported shared-RGBA transport candidate exists on the actual selected Blender graphics backend and is explicitly selected for conditional qualification.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_shared_image_acceptance.py
2. tests/acceptance/blender_fspt_async_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Compare the selected shared-image route to pinned-host presentation with identical completed raw images and numeric RGBA diagnostics.
3. Exercise real viewport resize, wrong-device/format refusal, delayed graphics fences, backend switch and owned teardown through the actual graphics route.
4. Retain image pairs, actual handle/fence traces, allocation peaks and terminal cleanup; scope evidence to this exact transport/runtime/mode.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Shared output matches the pinned reference under the same color interpretation and image dimensions.
2. Every attempted early graphics reuse is prevented and all imports/handles retire safely.
3. Geometry transport/RTX evidence is not accepted as a substitute for these RGBA-specific results.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify shared-RGBA color, fences, resize and teardown implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-089/native-shared-rgba-qualification.json
2. artifacts/fspt-execution/FSPT-089/pinned-shared-pixels.npz
3. artifacts/fspt-execution/FSPT-089/handle-fence-trace.jsonl
4. artifacts/fspt-execution/FSPT-089/shared-display-original.png
5. artifacts/fspt-execution/FSPT-089/shared-resize.mp4
6. artifacts/fspt-execution/FSPT-089/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:shared-rgba-qualification

**Negative control:** Delay a graphics consumer across resize and attempt to recycle its old image; the native control must establish and reject the hazard.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
