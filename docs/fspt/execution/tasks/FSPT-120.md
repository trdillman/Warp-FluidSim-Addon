# FSPT-120 — Qualify solver and authoritative-output preservation

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Preservation is a native ownership obligation separate from performance; it must cover shared and sibling paths. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-044](FSPT-044.md), [FSPT-049](FSPT-049.md), [FSPT-094](FSPT-094.md), [FSPT-101](FSPT-101.md), [FSPT-118](FSPT-118.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [70, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_bridge_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/acceptance/blender_cache_export_pipeline.py
4. fluidSim_warp_blender51/blender/render.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Compare identical authoritative fixture inputs with FSPT disabled, active, saturated and paused while exercising redraw/orbit/edit/Final preparation.
3. Use existing solver determinism or approved numerical invariants only within their established scope, retaining stateful Waves/Sheet Detail/whitewater and native output checks.
4. Exercise Production Cache Bake and frame restoration through their existing owners with no FSPT callback stepping or extra authoritative output mutation.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Renderer actions produce zero extra solver steps and no authored timestep, resolution, iteration or surface-quality change.
2. Required outputs and stateful evolution preserve the existing deterministic/numerical contracts.
3. Bake remains independent and post-render frame restoration matches established behavior.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify solver and authoritative-output preservation implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-120/native-solver-output-preservation.json
2. artifacts/fspt-execution/FSPT-120/matched-authoritative-settings.json
3. artifacts/fspt-execution/FSPT-120/solver-invariant-results.npz
4. artifacts/fspt-execution/FSPT-120/render-restoration-events.jsonl
5. artifacts/fspt-execution/FSPT-120/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#ownership-and-data-flow
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:solver-preservation

**Negative control:** Instrument a render callback that advances one extra solver step or drops a required output; the matched-owner/invariant acceptance must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
