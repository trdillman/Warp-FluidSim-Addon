# FSPT-050 — Apply fluid transforms and reflected winding exactly once

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Coordinate and normal parity demand careful geometric reasoning and FD review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-046](FSPT-046.md) |
| Advisory effort | [55, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_scene.py
2. fluidSim_warp_blender51/fspt/device_scene_kernels.py
3. fluidSim_warp_blender51/sim/device_surface.py
4. tests/render/test_fspt_device_scene_capture.py
5. tests/render/test_fspt_device_scene.py

## Work steps

1. Implement the qualified transformed device route from producer WORLD coordinates through the actual evaluated object transform once.
2. Transform shading normals using the approved normal rule and maintain geometric orientation under negative determinant and nonuniform scale.
3. Retain evaluated fallback for singular/unsupported transforms and verify unchanged transforms perform no extra geometry work.

## Proven completion gate

1. Identity, translation, rotation, nonuniform scale and reflection have unambiguous final coordinates/winding.
2. No second domain transform or inferred local-space conversion occurs.
3. Singular/nonfinite transforms cannot enter the accepted device scene.

## Outputs

1. Apply fluid transforms and reflected winding exactly once implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-050/transform-controls.json
2. artifacts/fspt-execution/FSPT-050/coordinate-correspondence.npz

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
2. file:fluidSim_warp_blender51/fspt/device_scene_kernels.py
3. file:fluidSim_warp_blender51/sim/device_surface.py
4. file:tests/render/test_fspt_device_scene.py
5. file:tests/render/test_fspt_device_scene_capture.py
6. source:device-scene

**Negative control:** Deliberately apply the domain transform twice and reverse only positions but not winding; the independent expected-coordinate control must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
