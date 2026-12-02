# FSPT-064 — Freeze per-asset query and update semantics

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Novel traversal semantics and immutable resource ownership require FD architecture. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-043](FSPT-043.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/device_scene.py
4. fluidSim_warp_blender51/fspt/kernels.py
5. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Define the proposed per-asset query result, stable asset/primitive/material correspondence and independent topology/position/transform update decisions using existing AssetSpan and SceneSnapshot records.
2. Specify exact equal-distance winner compatibility with the retained flattened reference and safe fallback if that compatibility is not achievable.
3. Freeze reader ownership, parent acceleration updates and update/rebuild classification before changing consumers; export FSPT-064.

## Proven completion gate

1. Every query covers all active assets and identifies its original primitive/material without ambiguity.
2. Tie semantics and exact material mapping cannot be relaxed to make the optimization pass.
3. Fixed connectivity/order is an explicit precondition for refit; counts alone never satisfy it.

## Outputs

1. Reviewed per-asset query/update contract exported as FSPT-064; the aggregate reference remains authoritative.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-064/asset-query-update-contract.json
2. artifacts/fspt-execution/FSPT-064/asset-contract-review.md

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#geometry-reuse-and-change-keys
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#task-3-prove-visible-live-output-and-ordinary-gpu-routing

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/device_scene.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_persistent_assets.py
6. interface:asset-query-contract

**Negative control:** Walk coplanar cross-asset ties, same-asset disjoint ties and equal-count rewiring through the contract; any undefined winner or update rule blocks adoption.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
