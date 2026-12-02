# FSPT-046 — Produce owned geometric and shading normal channels

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | GPU geometry semantics and normal orientation need FD reasoning and reviewer expertise. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-041](FSPT-041.md) |
| Advisory effort | [70, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/device_surface.py
2. fluidSim_warp_blender51/sim/surface.py
3. fluidSim_warp_blender51/fspt/device_scene_kernels.py
4. tests/surface/test_device_surface.py
5. tests/render/test_fspt_device_scene.py

## Work steps

1. Extend the device producer and destination ownership to generate/copy the declared final geometric and shading normal channels.
2. Preserve orientation and seam/corner semantics through displacement and world transformation.
3. Add degenerate-face, zero-length, reflected-winding and owner-retention controls within existing tests.

## Proven completion gate

1. Finite normalized shading normals and distinct boundary-orientation normals satisfy the declared channel contract.
2. Normal arrays are retained through copy and every reader and included in capacity reservations.
3. Degenerate or invalid inputs cannot publish a false ready packet.

## Outputs

1. Produce owned geometric and shading normal channels implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-046/device-normal-controls.json
2. artifacts/fspt-execution/FSPT-046/normal-channel-layout.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_scene_kernels.py
2. file:fluidSim_warp_blender51/sim/device_surface.py
3. file:fluidSim_warp_blender51/sim/surface.py
4. file:tests/render/test_fspt_device_scene.py
5. file:tests/surface/test_device_surface.py
6. source:device-scene
7. source:surface-pipeline

**Negative control:** Invert reflected-boundary normals or provide zero-length shading normals in controlled packets; packet validation must reject or choose the declared fallback.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
