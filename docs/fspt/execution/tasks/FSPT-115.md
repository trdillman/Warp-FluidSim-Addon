# FSPT-115 — Qualify exact Final rendering during viewport contention

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The existing worker handoff must be requalified with new assets/channels under actual contention. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-101](FSPT-101.md), [FSPT-102](FSPT-102.md), [FSPT-104](FSPT-104.md), [FSPT-107](FSPT-107.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [70, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_viewport_acceptance.py
2. tests/acceptance/blender_fspt_viewport_backend_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Invoke Final through the supported render entry point while views have pending and active geometry/trace work.
3. Verify viewport submissions pause, the exact requested live/cache state is pinned and the existing owner restores the frame after success/cancel/failure.
4. Resume views and retain raw Final diagnostic output, source provenance, arbiter sequence and every ownership handoff.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Final output belongs to the exact requested state; no latest-only substitution or renderer solver stepping occurs.
2. The same device arbiter governs Final and every viewport.
3. Cancellation/failure retains unsafe resources until checked drain and permits correct subsequent viewport recovery.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify exact Final rendering during viewport contention implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-115/native-final-contention.json
2. artifacts/fspt-execution/FSPT-115/final-handoff-events.jsonl
3. artifacts/fspt-execution/FSPT-115/exact-state-final.exr
4. artifacts/fspt-execution/FSPT-115/final-resume.mp4
5. artifacts/fspt-execution/FSPT-115/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:final-contention
4. native:gpu

**Negative control:** Ask for an unavailable exact state while a newer viewport image is ready; returning that newer image as Final must be rejected.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
