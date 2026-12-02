# FSPT-060 — Retain all renderer owners through the last reader

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Multi-reader lifetime accounting is FD-level work. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-046](FSPT-046.md), [FSPT-042](FSPT-042.md), [FSPT-047](FSPT-047.md), [FSPT-057](FSPT-057.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/surface_pool.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/async_backend.py
4. fluidSim_warp_blender51/fspt/final_handoff.py
5. tests/render/test_fspt_stream_retirement.py
6. tests/render/test_fspt_final_handoff_lifetime.py

## Work steps

1. Extend existing reader leases to include normals, attributes, material tables, acceleration and launch parameter owners.
2. Require all copy/build/trace readers to retire before destination reuse and count reader-held retired generations against the same two slots.
3. Add multiple-stream readers, aborted candidate, Final transfer and lost-event controls with explicit retained-owner assertions.

## Proven completion gate

1. No resource can be freed or mutated while any recorded reader remains unfinished.
2. A retired generation still consumes its slot and bytes.
3. Source lease and renderer-reader lease are released at their different completion boundaries.

## Outputs

1. Retain all renderer owners through the last reader implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-060/all-reader-lifetime-controls.json
2. artifacts/fspt-execution/FSPT-060/owner-retention-graph.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/async_backend.py
2. file:fluidSim_warp_blender51/fspt/device_backend.py
3. file:fluidSim_warp_blender51/fspt/final_handoff.py
4. file:fluidSim_warp_blender51/fspt/surface_pool.py
5. file:tests/render/test_fspt_final_handoff_lifetime.py
6. file:tests/render/test_fspt_stream_retirement.py
7. source:backend-lifetime
8. source:surface-pool

**Negative control:** Complete one reader while a second stream still references the same generation; reclaim must remain forbidden.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
