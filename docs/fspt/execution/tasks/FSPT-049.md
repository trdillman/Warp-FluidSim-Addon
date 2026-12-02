# FSPT-049 — Qualify demand preservation on the real publication path

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Actual owner interactions cannot be established by host mocks; this is a focused native acceptance gate. |
| Phase / milestones | M2 / M2 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-044](FSPT-044.md), [FSPT-045](FSPT-045.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [55, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_surface_acceptance.py
2. tests/acceptance/blender_fspt_device_bridge_acceptance.py
3. tests/acceptance/blender_fspt_surface_pool_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Exercise the existing native runners with FSPT absent, active, saturated and withdrawn while native output, another viewport and an export consumer are independently required.
3. Compare matched solver/surface settings, stateful update evidence and authoritative outputs; observe early-denial counters.
4. Exercise the established bake path independently and retain final source/publication identities.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Every mandatory output remains available in all demand combinations.
2. Matched stateful invariants are unchanged and no renderer-triggered solver step occurs.
3. Full-pool optional demand performs no forbidden upstream materialization or lease work.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify demand preservation on the real publication path implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-049/native-demand-parity.json
2. artifacts/fspt-execution/FSPT-049/solver-surface-invariants.npz
3. artifacts/fspt-execution/FSPT-049/materialization-counters.json
4. artifacts/fspt-execution/FSPT-049/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:demand-preservation
4. native:gpu

**Negative control:** Keep a native output consumer alive after withdrawing FSPT and use an intentionally dropped requirement to prove the acceptance detects missing output.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
