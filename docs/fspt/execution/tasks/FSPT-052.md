# FSPT-052 — Bind new channels to the final surface and Sheet Detail recipe

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Existing producer parity is retained; this extends its unqualified detailed recipe coverage through the same owner. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-044](FSPT-044.md), [FSPT-038](FSPT-038.md) |
| Advisory effort | [50, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/sim/surface.py
2. fluidSim_warp_blender51/sim/device_surface.py
3. tests/surface/test_device_surface.py
4. tests/surface/test_surface_pipeline_ownership.py

## Work steps

1. Bind the newly added normal/attribute channels to the existing final render-surface recipe, resolution and Sheet Detail stage rather than recreating the verified geometry producer.
2. Extend producer controls to cover new-channel correspondence with detail enabled/disabled, thin features, same-frame settings rebuild and differing render versus preview recipes.
3. Ensure build stamps preserve the state actually used if a previously cached surface is reused.

## Proven completion gate

1. The packet source/build identity points to the final recipe and actual detail state used.
2. Render/preview resolution differences and same-frame rebuilds create the required distinct build/publication identities.
3. No quality reduction or detail skip is introduced to satisfy device admission.

## Outputs

1. Bind new channels to the final surface and Sheet Detail recipe implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-052/final-recipe-controls.json
2. artifacts/fspt-execution/FSPT-052/sheet-detail-source-stamps.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/sim/device_surface.py
2. file:fluidSim_warp_blender51/sim/surface.py
3. file:tests/surface/test_device_surface.py
4. file:tests/surface/test_surface_pipeline_ownership.py
5. source:surface-pipeline

**Negative control:** Supply raw or preview-recipe geometry with a final-recipe stamp; the parity/correspondence control must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
