# FSPT-037 — Implement ordinary GPU eligibility without clearing uncertainty

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Shared eligibility changes need FD implementation and independent FD review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-036](FSPT-036.md) |
| Advisory effort | [60, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/blender/fspt_device_scene.py
4. tests/render/test_fspt_device_scene_capture.py
5. tests/runtime/test_fspt_device_runtime.py

## Work steps

1. Implement the reviewed exclusive observation boundary and its latched evaluated-fallback state using existing publication and capability owners.
2. Invalidate delayed selections when manual edits or observation gaps occur; allow recovery only through the reviewed qualifying boundary.
3. Extend existing runtime/capture controls for native-only updates, manual-only edits, coalesced edits, skipped publication and recovery.

## Proven completion gate

1. Native-only ordinary updates can select GPU_FINAL under the declared supported subset.
2. Every ambiguous or manual edit takes evaluated fallback until an explicit qualifying observation.
3. No added unconditional depsgraph flush or solver step is invoked by route selection.

## Outputs

1. Implement ordinary GPU eligibility without clearing uncertainty implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-037/eligibility-regressions.json
2. artifacts/fspt-execution/FSPT-037/route-transition-trace.json
3. artifacts/fspt-execution/FSPT-037/source-diff.patch

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
3. file:fluidSim_warp_blender51/blender/fspt_engine.py
4. file:tests/render/test_fspt_device_scene_capture.py
5. file:tests/runtime/test_fspt_device_runtime.py
6. source:blender-device-eligibility

**Negative control:** Inject a later successful native publication after a coalesced edit without the required observation; the fallback latch must remain set.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
