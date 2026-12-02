# FSPT-118 — Qualify the combined fifty-cycle lifecycle stress

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Combined stress can reveal interactions absent from individual transitions and is a frozen functional exit. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-105](FSPT-105.md), [FSPT-106](FSPT-106.md), [FSPT-107](FSPT-107.md), [FSPT-115](FSPT-115.md), [FSPT-116](FSPT-116.md), [FSPT-108](FSPT-108.md), [FSPT-109](FSPT-109.md), [FSPT-110](FSPT-110.md), [FSPT-111](FSPT-111.md), [FSPT-112](FSPT-112.md), [FSPT-113](FSPT-113.md), [FSPT-114](FSPT-114.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [90, 190] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_device_viewport_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend the existing combined lifecycle scenario to cover the qualified ordinary GPU, evaluated fallback and selected transport with an explicit per-cycle stimulus schedule.
3. Run at least 50 complete cycles combining delayed readers, real view edits/resize, source/owner transitions and recovery rather than counting setup iterations.
4. Validate cycle completeness, no stale display and bounded allocations across the whole sequence; retain original temporal evidence.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. At least 50 complete documented lifecycle cycles pass with all required transition classes covered.
2. No crash, deadlock, stale presentation or leaked/early-released owner occurs.
3. The last cycle remains within the same two-generation/one-quantum/pending-descriptor bounds as the first.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify the combined fifty-cycle lifecycle stress implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-118/native-50-cycle-lifecycle.json
2. artifacts/fspt-execution/FSPT-118/cycle-stimuli-results.jsonl
3. artifacts/fspt-execution/FSPT-118/cycle-allocation-events.jsonl
4. artifacts/fspt-execution/FSPT-118/lifecycle-stress.mp4
5. artifacts/fspt-execution/FSPT-118/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
2. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#5-a-b-c-d-measurement-protocol

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:expanded-lifecycle-stress
4. native:gpu

**Negative control:** Remove a cycle outcome or duplicate a prior cycle receipt; the evidence validator must reject the claimed 50-cycle result.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
