# FSPT-043 — Separate connectivity, position and attribute revisions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Revision design is shared across producer and acceleration and requires FD architecture. |
| Phase / milestones | M2/M3 / M2, M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/device_scene.py
3. fluidSim_warp_blender51/sim/device_surface.py
4. fluidSim_warp_blender51/blender/fspt_scene.py
5. tests/render/test_fspt_contracts.py
6. tests/render/test_fspt_device_scene.py

## Work steps

1. Represent authoritative topology/connectivity, positions and attribute revisions independently at admitted capture/build boundaries.
2. Classify equal-count index reorder and primitive-layout changes as topology changes; do not use solver/grid generation or counts as proof.
3. Add controls for same-count rewire, vertex-order change, same-frame rebuild, timeline-only advancement and attribute-only updates.

## Proven completion gate

1. Equal counts never authorize refit when connectivity/order changed.
2. Timeline-only changes retain geometry provenance without unnecessary capture/hash work.
3. Expensive fingerprints occur only at admitted capture/audit boundaries, never every draw.

## Outputs

1. Separate connectivity, position and attribute revisions implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-043/geometry-revision-controls.json
2. artifacts/fspt-execution/FSPT-043/capture-fingerprint-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:fluidSim_warp_blender51/sim/device_surface.py
5. file:tests/render/test_fspt_contracts.py
6. file:tests/render/test_fspt_device_scene.py
7. interface:geometry-revisions
8. source:device-scene

**Negative control:** Rewire faces with identical vertex/triangle counts and unchanged grid topology; geometry identity must change.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
