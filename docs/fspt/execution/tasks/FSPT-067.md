# FSPT-067 — Implement per-asset nearest-hit traversal with exact tie parity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Traversal equivalence is a novel numerical algorithm with documented historical mismatch risk; FD implementation/review is required. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-065](FSPT-065.md), [FSPT-066](FSPT-066.md) |
| Advisory effort | [100, 210] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/device_backend.py
4. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Implement the accepted multi-asset query mechanism without dropping active assets or silently altering the aggregate winner rule.
2. Compare first hits and diagnostic pixels against every independent flat-oracle case, including nested overlaps and same-asset ties.
3. Keep the aggregate route selectable and make optimization adoption conditional on exact winner compatibility.

## Proven completion gate

1. Nearest-hit distance, primitive/material identity and diagnostic pixels match the retained reference on the full adversarial corpus.
2. No asset iteration order changes a reference winner.
3. If exact tie compatibility fails, the aggregate path remains selected and the task reports the unresolved mechanism.

## Outputs

1. Implement per-asset nearest-hit traversal with exact tie parity implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-067/per-asset-query-controls.json
2. artifacts/fspt-execution/FSPT-067/tie-mismatch-or-parity.npz

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/device_backend.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_persistent_assets.py
5. source:persistent-assets
6. source:ray-query

**Negative control:** Reverse asset order and force equal-distance overlapping emissive primitives; a naive first-asset winner must be rejected.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
