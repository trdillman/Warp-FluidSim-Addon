# FSPT-036 — Freeze the ordinary-edit observation boundary

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal ownership and Blender evaluation semantics require frontier architectural reasoning; a fabricated clean observation would invalidate the entire route. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/blender/fspt_device_scene.py
4. fluidSim_warp_blender51/blender/surface_publication.py
5. tests/render/test_fspt_device_scene_capture.py

## Work steps

1. Trace native publication and manual/depsgraph edits to the deepest shared eligibility owner and enumerate ordinary viewport, Final and fallback callers.
2. Define the exact observation boundary that can certify a native-only edit; specify persistent evaluated fallback whenever a coalesced edit remains ambiguous.
3. Add executable coalesced native/manual edit stimuli and document which immutable revision authorizes recovery; prohibit an extra solver-critical-path depsgraph flush.

## Proven completion gate

1. Every production caller has an identified eligibility decision and uncertainty path.
2. A manual edit coalesced with a native publication cannot be certified by publication success alone.
3. The proposed boundary and recovery rule receive independent review before consumer edits.

## Outputs

1. Freeze the ordinary-edit observation boundary implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-036/ordinary-edit-boundary.md
2. artifacts/fspt-execution/FSPT-036/coalesced-edit-controls.json
3. artifacts/fspt-execution/FSPT-036/caller-map.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#task-3-prove-visible-live-output-and-ordinary-gpu-routing
2. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#evaluated-mesh-commit-and-capture-protocol

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
3. file:fluidSim_warp_blender51/blender/fspt_engine.py
4. file:fluidSim_warp_blender51/blender/surface_publication.py
5. file:tests/render/test_fspt_device_scene_capture.py
6. source:blender-device-eligibility

**Negative control:** Coalesce a native surface update with a user geometry edit at the same observation boundary; the current/proposed checker must demonstrate the ambiguous path and forbid GPU selection.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
