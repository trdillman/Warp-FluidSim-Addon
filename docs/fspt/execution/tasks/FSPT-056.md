# FSPT-056 — Invalidate route eligibility for unsupported semantics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Eligibility propagates across shared lifecycle seams and requires FD reasoning. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-053](FSPT-053.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_scene.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/blender/fspt_bridge.py
4. fluidSim_warp_blender51/fspt/viewport.py
5. tests/render/test_fspt_device_scene_capture.py
6. tests/render/test_fspt_viewport.py

## Work steps

1. Re-evaluate modifier, transform, instance, material and required-attribute capability on their revisions using the existing scene boundary.
2. Carry capability revision through pending/submitted/completed work and preserve explicit evaluated fallback for unsupported semantics.
3. Add controls where an old GPU image completes after a route-invalidating edit without epoch/frame changes.

## Proven completion gate

1. Every unsupported effect is rendered through the evaluated reference or visibly refused; none is silently omitted.
2. An invalidated GPU completion is rejected even when frame and epoch numbers match.
3. Recovery adopts a new accepted snapshot/history rather than relabeling old pixels.

## Outputs

1. Invalidate route eligibility for unsupported semantics implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-056/capability-transition-controls.json
2. artifacts/fspt-execution/FSPT-056/submitted-route-identity.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_bridge.py
2. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
4. file:fluidSim_warp_blender51/fspt/viewport.py
5. file:tests/render/test_fspt_device_scene_capture.py
6. file:tests/render/test_fspt_viewport.py
7. source:blender-device-eligibility
8. source:viewport-lifecycle

**Negative control:** Add an unsupported modifier while holding an old GPU completion and keep timeline/epoch fixed; that completion must remain ineligible.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
