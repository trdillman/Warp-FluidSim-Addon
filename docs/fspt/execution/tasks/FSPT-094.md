# FSPT-094 — Suppress only duplicate replacement preview drawing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The change spans presentation owners and must preserve user-visible channels; frontier integration is appropriate. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-040](FSPT-040.md), [FSPT-056](FSPT-056.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/viewport_overlay.py
3. fluidSim_warp_blender51/blender/gpu_particle_renderer.py
4. fluidSim_warp_blender51/blender/liquid_preview/passes.py
5. tests/render/test_fspt_engine_boundary.py
6. tests/cache_io/test_output_publication_visibility.py

## Work steps

1. Identify which existing liquid/particle preview passes FSPT actually replaces in its own viewport and preserve diagnostic overlays.
2. Apply viewport-scoped suppression only for already represented channels, preserving required whitewater/particle channels and other viewports/output consumers.
3. Add mixed-engine views, unsupported channel, overlay enabled and engine-switch recovery controls.

## Proven completion gate

1. No channel is silently omitted because another FSPT channel is active.
2. Duplicate replacement passes are suppressed only in the relevant FSPT view.
3. Other views, exports and requested diagnostics remain unchanged.

## Outputs

1. Suppress only duplicate replacement preview drawing implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-094/preview-ownership-controls.json
2. artifacts/fspt-execution/FSPT-094/per-view-channel-demand.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/blender/gpu_particle_renderer.py
3. file:fluidSim_warp_blender51/blender/liquid_preview/passes.py
4. file:fluidSim_warp_blender51/blender/viewport_overlay.py
5. file:tests/cache_io/test_output_publication_visibility.py
6. file:tests/render/test_fspt_engine_boundary.py
7. source:viewport-preview-ownership

**Negative control:** Enable a required visible channel not yet represented by FSPT while suppressing liquid preview; the channel must remain visible through its declared route or produce an explicit unsupported result.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
