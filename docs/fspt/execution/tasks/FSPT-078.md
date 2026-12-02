# FSPT-078 — Qualify native refit equivalence and total update cost

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | This combines native API assumptions, numerical equivalence and optimization value at one reviewable boundary. |
| Phase / milestones | M3 / M3 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-069](FSPT-069.md), [FSPT-070](FSPT-070.md), [FSPT-077](FSPT-077.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_persistent_assets.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise position-only deformation, changed connectivity/count/order, growth/shrink and delayed readers against a fresh full rebuild.
3. Measure completed refit-plus-trace and rebuild-plus-trace durations separately with matching geometry/camera/diagnostic settings.
4. Inject failed in-place update/build and verify recovery never revives mutated accepted state.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Refit output matches full rebuild including exact material/tie behavior.
2. Changed topology always takes the required rebuild route.
3. Refit is enabled only where it improves measured total update-plus-trace cost and all ownership controls pass; otherwise retain rebuild.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify native refit equivalence and total update cost implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-078/native-refit-parity-cost.json
2. artifacts/fspt-execution/FSPT-078/update-trace-events.jsonl
3. artifacts/fspt-execution/FSPT-078/rebuild-refit-images.npz
4. artifacts/fspt-execution/FSPT-078/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:refit-qualification

**Negative control:** Attempt refit after equal-count rewiring and while an old reader is live; both must be rejected for their respective preconditions.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
