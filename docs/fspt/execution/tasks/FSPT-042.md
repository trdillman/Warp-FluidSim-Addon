# FSPT-042 — Produce fluid color, viscosity and display-color channels

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Attribute interpolation is a novel GPU/data-domain boundary; FD implementation avoids silent shading drift. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md) |
| Advisory effort | [70, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/device_surface.py
2. fluidSim_warp_blender51/sim/surface.py
3. fluidSim_warp_blender51/fspt/device_scene.py
4. fluidSim_warp_blender51/fspt/device_scene_kernels.py
5. tests/surface/test_device_surface.py
6. tests/render/test_fspt_device_scene.py

## Work steps

1. Trace the existing authoritative color/viscosity/display-color source and implement declared device interpolation and fallback semantics.
2. Carry attribute revision, active count, domain and ownership alongside final surface geometry.
3. Extend channel-demand controls so absent unsupported attributes force evaluated fallback before capture rather than silently substituting a material.

## Proven completion gate

1. Each attribute has an independently checkable correspondence to evaluated output.
2. Missing required channels cannot be marked ready or sampled from stale storage.
3. Attribute-only changes preserve topology identity while invalidating the appropriate shading state.

## Outputs

1. Produce fluid color, viscosity and display-color channels implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-042/fluid-attribute-controls.json
2. artifacts/fspt-execution/FSPT-042/attribute-source-map.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_scene.py
2. file:fluidSim_warp_blender51/fspt/device_scene_kernels.py
3. file:fluidSim_warp_blender51/sim/device_surface.py
4. file:fluidSim_warp_blender51/sim/surface.py
5. file:tests/render/test_fspt_device_scene.py
6. file:tests/surface/test_device_surface.py
7. source:device-scene
8. source:surface-pipeline

**Negative control:** Use geometry-correct packets with wrong attribute revision, swapped domain or previous-state values; controls must reject them.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
