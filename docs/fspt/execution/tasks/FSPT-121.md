# FSPT-121 — Qualify save/reopen with retired renderer resources

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Load handlers and RNA lifetime need actual Blender evidence on the integrated resource model. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-099](FSPT-099.md), [FSPT-103](FSPT-103.md), [FSPT-104](FSPT-104.md), [FSPT-118](FSPT-118.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_handler_persistence_gate.py
3. tests/acceptance/blender_fspt_device_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Use a disposable fixture copy in the existing private-profile route to save/reopen with FSPT active and delayed old readers.
3. Verify handler persistence, subscription retirement, new scene/owner tokens and current-source reconstruction after reopening.
4. Retain original reopened output, callback counts and safe old-resource cleanup with no persistent profile changes.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. No old-process/old-scene GPU pointer or subscription becomes eligible after reopen.
2. Handlers are persistent where required and are not duplicated; no stale timer/work survives without an active owner.
3. The reopened file remains a valid live fixture at its required start/state policy and produces changing owned output.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify save/reopen with retired renderer resources implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-121/native-save-reopen.json
2. artifacts/fspt-execution/FSPT-121/handler-subscription-events.jsonl
3. artifacts/fspt-execution/FSPT-121/reopened-original.png
4. artifacts/fspt-execution/FSPT-121/save-reopen.mp4
5. artifacts/fspt-execution/FSPT-121/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:save-reopen

**Negative control:** Reuse a prior scene token or leave a duplicate handler subscription across load; the lifecycle acceptance must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
