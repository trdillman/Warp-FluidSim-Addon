# FSPT-039 — Qualify ordinary activation and coalesced-edit fallback

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native causal evidence and route selection need frontier integration work; image/identity evidence requires independent review. |
| Phase / milestones | M2 / M2 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-037](FSPT-037.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_viewport_acceptance.py
2. tests/acceptance/blender_fspt_device_bridge_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend the existing native acceptance scenario to activate FSPT through ordinary UI/publication flow instead of controlled pool selection.
3. Exercise native-only update, coalesced manual edit, fallback persistence and qualified recovery with actual depsgraph events and state-linked output.
4. Correlate route receipts with original viewport captures and evaluated comparison geometry.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. At least two changing ordinary eligible source states select GPU_FINAL through the ordinary route.
2. Coalesced edits visibly fall back and are never erased by an unrelated later publication.
3. The evaluated comparator contains the manual edit; no missing effect or stale GPU presentation is accepted.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify ordinary activation and coalesced-edit fallback implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-039/ordinary-activation.json
2. artifacts/fspt-execution/FSPT-039/route-events.jsonl
3. artifacts/fspt-execution/FSPT-039/gpu-evaluated-arrays.npz
4. artifacts/fspt-execution/FSPT-039/original-viewport.png
5. artifacts/fspt-execution/FSPT-039/edit-recovery.mp4
6. artifacts/fspt-execution/FSPT-039/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:ordinary-gpu-route

**Negative control:** Apply a real manual mesh/modifier edit in the same event interval as native publication and delay the old GPU completion; that completion must be rejected.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
