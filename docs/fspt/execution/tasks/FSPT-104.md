# FSPT-104 — Keep Blender capture on its owning context

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The verification is a bounded integration audit with narrow executable controls; MB implementation and FD review are suitable. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-101](FSPT-101.md), [FSPT-103](FSPT-103.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/fspt_scene.py
3. fluidSim_warp_blender51/blender/fspt_device_scene.py
4. fluidSim_warp_blender51/fspt/final_handoff.py
5. tests/render/test_fspt_engine_boundary.py
6. tests/render/test_fspt_lightweight_boundary.py

## Work steps

1. Verify every new capture/update/draw/Final path uses the supported owning callback context and hands workers only immutable owned data.
2. Add thread-sensitive source objects that reject access outside the owning context and audit worker payload reachability for live Blender objects.
3. Retain the existing split where draw presents completed images and does not extract, trace, block on the whole device or step the solver.

## Proven completion gate

1. No ongoing Python worker reads live bpy objects or mutable producer storage.
2. Draw performs only completed-image acquisition/presentation and graphics-context work.
3. Main-thread capture releases temporary Blender data before the immutable worker handoff.

## Outputs

1. Keep Blender capture on its owning context implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-104/callback-thread-boundary-controls.json
2. artifacts/fspt-execution/FSPT-104/worker-owned-input-audit.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/blender/fspt_scene.py
4. file:fluidSim_warp_blender51/fspt/final_handoff.py
5. file:tests/render/test_fspt_engine_boundary.py
6. file:tests/render/test_fspt_lightweight_boundary.py
7. source:blender-engine
8. source:final-handoff

**Negative control:** Place a live Blender-like object in a worker payload and trigger access from the worker; the boundary control must fail before dispatch.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
