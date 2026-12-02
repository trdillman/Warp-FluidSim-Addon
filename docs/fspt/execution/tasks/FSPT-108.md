# FSPT-108 — Qualify cancel and fault responsiveness on bounded work

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Responsiveness and safe error handling must be measured together on real callbacks and GPU work. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-061](FSPT-061.md), [FSPT-095](FSPT-095.md), [FSPT-096](FSPT-096.md), [FSPT-102](FSPT-102.md), [FSPT-103](FSPT-103.md), [FSPT-033](FSPT-033.md), [FSPT-028](FSPT-028.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [75, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise cancel during tracing and controlled copy/build/dispatch/presentation/OOM failures through the established acceptance injection points.
3. Measure monotonic cancel acknowledgment, control usability and separate GPU drain while retaining pending-owner and visible-diagnostic evidence.
4. Recover through the existing owned lifecycle without device reset, unrelated-process termination or unproven release.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Cancel acknowledgment is at most 250 ms and controls usable within 1 s for a passing claimed configuration.
2. Running work is never falsely described as preempted; drain latency is reported separately.
3. Each injected fault yields its intended diagnostic and safe owner retention, with no stale post-cancel submission.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify cancel and fault responsiveness on bounded work implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-108/native-cancel-faults.json
2. artifacts/fspt-execution/FSPT-108/cancel-control-drain-timings.jsonl
3. artifacts/fspt-execution/FSPT-108/fault-recovery.mp4
4. artifacts/fspt-execution/FSPT-108/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
2. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#4-quality-presets-and-the-joint-live-gate

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:cancel-faults
4. native:gpu

**Negative control:** Fail a completion event after cancel while a trace still holds input; the runner must detect any early resource release or false clean receipt.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
