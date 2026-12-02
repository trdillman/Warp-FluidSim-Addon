# FSPT-087 — Integrate RTX geometry builds and qualified updates

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native acceleration/update lifetime is FD-level integration. |
| Phase / milestones | M4 / M4 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-084](FSPT-084.md), [FSPT-053](FSPT-053.md), [FSPT-064](FSPT-064.md), [FSPT-070](FSPT-070.md) |
| Advisory effort | [90, 180] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:fluidSim_warp_blender51/fspt/native_backend.py
2. PROPOSED:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
3. fluidSim_warp_blender51/fspt/device_scene.py
4. fluidSim_warp_blender51/fspt/surface_pool.py
5. tests/render/test_fspt_device_backend.py

## Work steps

1. Adapt accepted renderer-owned geometry/assets to the reviewed RTX acceleration inputs using existing source and reader leases.
2. Implement backend-specific build/update decisions, scratch ownership and parent/instance changes without assuming Warp or historical wrapper refit rules apply.
3. Add wrong-count/index, unsupported compaction/update, graph-capture and failed-build controls.

## Proven completion gate

1. Only validated accepted geometry is submitted and no whole-scene validation readback is silently added.
2. Update preconditions are checked for actual selected backend/runtime; unsupported cases rebuild or fail explicitly.
3. Acceleration and scratch remain alive through all native build/trace readers and inside the same capacity ledger.

## Outputs

1. Integrate RTX geometry builds and qualified updates implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-087/rtx-acceleration-controls.json
2. artifacts/fspt-execution/FSPT-087/native-acceleration-owner-ledger.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/device_scene.py
2. file:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
3. file:fluidSim_warp_blender51/fspt/native_backend.py
4. file:fluidSim_warp_blender51/fspt/surface_pool.py
5. file:tests/render/test_fspt_device_backend.py
6. source:resource-budget
7. source:rtx-adapter

**Negative control:** Attempt an update after changed primitive connectivity or an incompatible compacted structure; the selected update path must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
