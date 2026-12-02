# FSPT-085 — Qualify the explicit pinned-host display transport

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Display correctness requires the real graphics route and original visible evidence. |
| Phase / milestones | M4 / M4 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-082](FSPT-082.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_p0_runtime_acceptance.py
3. fluidSim_warp_blender51/blender/fspt_engine.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Use the actual selected Blender graphics backend to present completed scene-linear ramps, alpha-edge diagnostics and state-linked FSPT images through the pinned-host path.
3. Exercise actual viewport resize, delayed transfer, repeated draws and graphics-resource retirement while recording draw-submission identity.
4. Compare raw render/readback and original viewport evidence at the declared Standard/None/sRGB diagnostic setting; preserve the separate full color-management obligation.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Presented content corresponds to the submitted completed image and declared single display-transform boundary.
2. No copy/texture resource is reused before its relevant completion/fence.
3. Transport/backend identity, resize and truthful draw-submission timing are retained; no physical scan-out claim is made.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify the explicit pinned-host display transport implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-085/native-pinned-transport.json
2. artifacts/fspt-execution/FSPT-085/scene-linear-ramps.exr
3. artifacts/fspt-execution/FSPT-085/display-readback.npz
4. artifacts/fspt-execution/FSPT-085/original-viewport.png
5. artifacts/fspt-execution/FSPT-085/resize-transfer.mp4
6. artifacts/fspt-execution/FSPT-085/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#gpu-lifetime-and-responsive-presentation
2. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#4-quality-presets-and-the-joint-live-gate

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:pinned-display

**Negative control:** Inject a repeated display transform or reuse a texture before its controlled fence; the diagnostic comparison or lifetime assertion must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
