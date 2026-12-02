# FSPT-077 — Qualify native per-asset nearest-hit and tie parity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Actual Warp traversal tie behavior cannot be inferred from host results. |
| Phase / milestones | M3 / M3 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-065](FSPT-065.md), [FSPT-067](FSPT-067.md), [FSPT-068](FSPT-068.md), [FSPT-072](FSPT-072.md), [FSPT-073](FSPT-073.md), [FSPT-074](FSPT-074.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_persistent_assets.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend the existing native persistent-assets runner to compare selected per-asset traversal against the frozen flat oracle at the exact candidate.
3. Exercise all retained and added tie cases, mixed static/fluid geometry, instances, material offsets and authoritative removal.
4. Retain raw ray-hit/material records, exact diagnostic image pairs and wrong-winner control results.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Every tie and ordinary query case matches the independent flattened primitive/material winner and exact diagnostic pixels.
2. Removed/empty assets cannot leave stale hits, and all active assets remain queryable.
3. A mismatch keeps the aggregate path selected and marks per-asset adoption failed.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify native per-asset nearest-hit and tie parity implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-077/native-per-asset-parity.json
2. artifacts/fspt-execution/FSPT-077/ray-hit-materials.npz
3. artifacts/fspt-execution/FSPT-077/flat-reference.exr
4. artifacts/fspt-execution/FSPT-077/asset-candidate.exr
5. artifacts/fspt-execution/FSPT-077/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:asset-parity
4. native:gpu

**Negative control:** Run wrong-material and reversed asset tie-winner controls through the same native comparator; both must fail.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
