# FSPT-079 — Qualify persistent resource accounting under saturation

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native allocation observations are necessary because explicit geometry accounting excludes opaque backend memory. |
| Phase / milestones | M3/M5 / M3, M5 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-075](FSPT-075.md), [FSPT-076](FSPT-076.md), [FSPT-077](FSPT-077.md), [FSPT-078](FSPT-078.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [60, 125] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_persistent_assets.py
2. tests/acceptance/blender_fspt_viewport_backend_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise bounded changing geometry, camera/shading reuse, resize and reader-held replacements under actual candidate allocation tracking.
3. Reconcile uploads/build/refit/allocation counters with explicit capacity and observed renderer/native allocations including retired resources.
4. Measure the candidate combined-memory peak and document any unaccounted residual for the later full workload gate.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Two geometry slots and the frozen one-quantum rule hold under all controlled saturation cases.
2. Unchanged/camera/shading paths perform zero unintended geometry work.
3. Peak and categories are reported truthfully; no more than 80% observed physical VRAM may be used in a passing claimed configuration.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify persistent resource accounting under saturation implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-079/native-resource-accounting.json
2. artifacts/fspt-execution/FSPT-079/allocation-events.jsonl
3. artifacts/fspt-execution/FSPT-079/combined-memory-samples.jsonl
4. artifacts/fspt-execution/FSPT-079/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:resource-accounting

**Negative control:** Retain an old generation across growth and verify that a ledger omitting it is rejected by the native event/capacity reconciliation.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
