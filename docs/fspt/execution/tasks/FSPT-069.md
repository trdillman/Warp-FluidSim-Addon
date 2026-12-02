# FSPT-069 — Classify refit eligibility for the locked Warp runtime

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Version-sensitive GPU API assumptions and geometry identity need FD reasoning; source review precedes native adoption. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-043](FSPT-043.md), [FSPT-064](FSPT-064.md), [FSPT-066](FSPT-066.md) |
| Advisory effort | [55, 115] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/backend.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/contracts.py
4. tests/render/test_fspt_persistent_assets.py
5. tests/acceptance/blender_fspt_persistent_assets.py

## Work steps

1. Verify the locked Warp 1.19.0 Mesh update/refit preconditions from installed source/documentation and bind the observed API without relying on historical 1.18 text.
2. Implement classification requiring unchanged connectivity, vertex order, primitive counts/layout and compatible backing ownership.
3. Add controls distinguishing position-only motion, equal-count rewiring, reordered vertices, changed active ranges and unsupported update modes.

## Proven completion gate

1. Only proven fixed-connectivity/order changes can request refit.
2. Changed indices/count/layout or owner replacement require rebuild of affected structures.
3. The interface records the actual current-runtime preconditions and refuses unsupported calls.

## Outputs

1. Classify refit eligibility for the locked Warp runtime implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-069/warp119-update-binding.json
2. artifacts/fspt-execution/FSPT-069/refit-classification-controls.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/device_backend.py
4. file:tests/acceptance/blender_fspt_persistent_assets.py
5. file:tests/render/test_fspt_persistent_assets.py
6. source:persistent-assets

**Negative control:** Keep counts constant while changing index connectivity; the refit branch must remain unreachable.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
