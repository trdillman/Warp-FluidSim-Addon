# FSPT-055 — Qualify Waves, Sheet Detail, normals and fluid attributes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Final surface semantics require real GPU/evaluated references and independent high-risk review. |
| Phase / milestones | M2 / M2 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-046](FSPT-046.md), [FSPT-042](FSPT-042.md), [FSPT-051](FSPT-051.md), [FSPT-052](FSPT-052.md), [FSPT-053](FSPT-053.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [80, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_surface_acceptance.py
2. tests/acceptance/blender_fspt_device_consumer_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Capture paired final GPU/evaluated output for Waves and Sheet Detail off/on and thin detail using matching authoritative solver/surface inputs.
3. Evaluate split normals, color, viscosity and display-color diagnostics through approved simple diagnostic shading without claiming full material qualification.
4. Retain state-linked array and image comparisons plus actual host-transfer counters for each consumer-demand combination.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Positions meet 1e-6 m absolute/zero-relative tolerance; indices/material correspondence is exact.
2. Normals meet 0.1 degrees; attributes meet relative 1e-5 with absolute floor 1e-6.
3. Thin/detail output and state evolution agree with evaluated output and no required host consumer is suppressed.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify Waves, Sheet Detail, normals and fluid attributes implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-055/waves-detail-attribute-parity.json
2. artifacts/fspt-execution/FSPT-055/channel-arrays.npz
3. artifacts/fspt-execution/FSPT-055/paired-diagnostics.exr
4. artifacts/fspt-execution/FSPT-055/thin-detail-original.png
5. artifacts/fspt-execution/FSPT-055/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:surface-semantic-parity

**Negative control:** Feed pre-wave positions, stale viscosity or a permuted corner-normal channel separately; each parity control must reject the intended mismatch.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
