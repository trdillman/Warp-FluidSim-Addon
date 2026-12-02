# FSPT-062 — Qualify two-slot capacity and native fault retirement

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This directly tests the native lifetime and saturation boundary. |
| Phase / milestones | M2/M5 / M2, M5 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-060](FSPT-060.md), [FSPT-061](FSPT-061.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_surface_pool_acceptance.py
2. tests/acceptance/blender_fspt_device_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise active, candidate and retired generations with delayed multiple readers on the certified device.
3. Attempt a third generation, allocation/copy/build failure and unavailable retirement through the existing native acceptance injection boundaries.
4. Verify continued required native output, safe eligible fallback and eventual owned drain without exceeding the fixed geometry capacity.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Maximum occupied total generations is two, including retired records.
2. Denied or failed capture never overwrites a reader-visible array and never creates hidden capacity.
3. Failure receipts show safe retention until actual completion and a truthful final cleanup result.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify two-slot capacity and native fault retirement implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-062/native-slot-faults.json
2. artifacts/fspt-execution/FSPT-062/allocation-event-trace.jsonl
3. artifacts/fspt-execution/FSPT-062/retained-output-fingerprints.json
4. artifacts/fspt-execution/FSPT-062/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:pool-faults

**Negative control:** Hold two generations then request a third and fail a retirement fence; allocation count must stay bounded and the failure must not be reported as clean retirement.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
