# FSPT-109 — Qualify undo and redo across GPU scene revisions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Undo has distinct evaluated-data lifetime semantics and needs its own native decision. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-063](FSPT-063.md), [FSPT-080](FSPT-080.md), [FSPT-103](FSPT-103.md), [FSPT-033](FSPT-033.md), [FSPT-028](FSPT-028.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_device_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Apply a real geometry/material/capability edit, then undo and redo through Blender while an earlier GPU completion is deliberately delayed.
3. Trace evaluated/source/capability revisions and accepted snapshots at each undo boundary.
4. Capture visible restored content and the retirement of all superseded immutable resource records.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Undo/redo cannot reuse a stale GPU scene solely because the user-visible state resembles an earlier state.
2. Displayed geometry/material/capability matches the current evaluated undo result.
3. No duplicate handler, stale subscription or unretired-resource reuse occurs.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify undo and redo across GPU scene revisions implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-109/native-undo-redo.json
2. artifacts/fspt-execution/FSPT-109/undo-scene-revisions.jsonl
3. artifacts/fspt-execution/FSPT-109/undo-redo.mp4
4. artifacts/fspt-execution/FSPT-109/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:undo-redo

**Negative control:** Release the pre-undo completion after redo changes route eligibility at the same frame; it must be rejected.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
