# FSPT-073 — Remove authoritative empty and retired assets from queries

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This bounded lifecycle implementation fits MB with independent FD review. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-066](FSPT-066.md), [FSPT-070](FSPT-070.md) |
| Advisory effort | [40, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/backend.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/device_scene.py
4. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Implement affected-asset removal for authoritative empty, hidden/disabled owner and owner deletion while retaining reader-held resources safely.
2. Distinguish skipped empty payloads from a committed empty state and handle later nonempty regrowth.
3. Add ray-hit and resource-count controls for empty/nonempty transitions without resetting unrelated static assets.

## Proven completion gate

1. Authoritative empty/removed assets produce zero stale intersections.
2. Cadence-skipped empty temporary arrays cannot remove the last valid surface.
3. Unchanged assets retain their resource identity and material mapping.

## Outputs

1. Remove authoritative empty and retired assets from queries implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-073/asset-empty-removal-controls.json
2. artifacts/fspt-execution/FSPT-073/empty-regrowth-hit-records.npz

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/device_backend.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:tests/render/test_fspt_persistent_assets.py
5. source:persistent-assets

**Negative control:** Pass empty temporary arrays with publish_surface disabled; the current accepted fluid must not be treated as authoritative empty.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
