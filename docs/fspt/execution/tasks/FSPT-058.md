# FSPT-058 — Qualify real modifier and attribute fallback transitions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Real dependency-graph and presentation semantics need native GUI evidence. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-056](FSPT-056.md), [FSPT-039](FSPT-039.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_viewport_acceptance.py
2. tests/acceptance/blender_fspt_async_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Apply actual modifier, custom-normal/required-attribute and visibility edits in the ordinary viewport with a controlled delayed GPU result.
3. Record route/capability revisions, evaluated output and actual draw submissions before and after edit/recovery.
4. Retain original screenshots/recording showing the explicit fallback and the intended visible effect.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Delayed ineligible GPU output is never submitted for display.
2. The visible evaluated image includes each required effect and carries the new accepted route identity.
3. Removing the unsupported effect restores GPU eligibility only through the approved observation boundary.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify real modifier and attribute fallback transitions implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-058/native-fallback.json
2. artifacts/fspt-execution/FSPT-058/draw-route-trace.jsonl
3. artifacts/fspt-execution/FSPT-058/fallback-original.png
4. artifacts/fspt-execution/FSPT-058/fallback-transition.mp4
5. artifacts/fspt-execution/FSPT-058/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:route-transition

**Negative control:** Keep frame and epoch fixed while adding the modifier; a checker relying only on frame/epoch must be caught by the route-revision assertion.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
