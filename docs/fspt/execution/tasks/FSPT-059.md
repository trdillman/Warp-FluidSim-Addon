# FSPT-059 — Qualify producer reuse after copy completion

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Host event mocks cannot certify CUDA source lifetime. |
| Phase / milestones | M2 / M2 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-057](FSPT-057.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [55, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_surface_acceptance.py
2. tests/acceptance/blender_fspt_surface_pool_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend native controls to delay producer-ready, copy completion and tracing independently on the actual certified Warp/CUDA runtime.
3. Attempt producer reuse before and after copy-complete while the destination remains in use; hash retained destination content at the admitted audit boundary.
4. Record event order, lease queue delay, copy duration and every retained source owner.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Pre-copy producer reuse is prevented; post-copy reuse succeeds while tracing may still run.
2. Destination positions, normals and attributes remain unchanged after allowed producer reuse.
3. No device-wide synchronization is inserted into the ordinary copy path.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify producer reuse after copy completion implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-059/native-producer-lifetime.json
2. artifacts/fspt-execution/FSPT-059/event-order.jsonl
3. artifacts/fspt-execution/FSPT-059/destination-fingerprints.json
4. artifacts/fspt-execution/FSPT-059/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:producer-lifetime

**Negative control:** Attempt overwrite while a delayed copy still reads the producer; the control must establish the attempted hazard and prevent acceptance.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
