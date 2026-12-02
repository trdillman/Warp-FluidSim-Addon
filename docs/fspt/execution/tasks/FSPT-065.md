# FSPT-065 — Extend the independent flat-oracle tie corpus

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The bounded verifier extension is suitable for MB implementation after contract freeze; FD independently checks oracle independence. |
| Phase / milestones | M3 / M3 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-064](FSPT-064.md) |
| Advisory effort | [45, 95] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_persistent_assets.py
2. tests/render/test_fspt_persistent_assets.py

## Work steps

1. Preserve the existing five native tie cases and add cross-asset/same-asset adversarial reorder, reflected-instance and near-equal float-depth cases.
2. Expose independently flattened ray hit, primitive/material identity and diagnostic pixels for later candidate comparison.
3. Add intentionally wrong nearest/tie/material winners proving that the oracle assertions fail for the intended reasons.

## Proven completion gate

1. Every case has frozen geometry/camera/seed and an independent flat query reference.
2. The original five tie cases retain exact diagnostic pixel parity.
3. Wrong nearest, tie winner and material mapping controls each fail without changing tolerances.

## Outputs

1. Extend the independent flat-oracle tie corpus implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-065/tie-corpus.json
2. artifacts/fspt-execution/FSPT-065/flat-oracle-controls.json
3. artifacts/fspt-execution/FSPT-065/frozen-ray-cases.npz

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:tests/acceptance/blender_fspt_persistent_assets.py
2. file:tests/render/test_fspt_persistent_assets.py
3. source:persistent-assets-verifier

**Negative control:** Return a neighboring coplanar primitive with the same distance but another emissive material; the exact reference must detect it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
