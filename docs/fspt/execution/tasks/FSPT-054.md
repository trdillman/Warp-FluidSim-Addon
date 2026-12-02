# FSPT-054 — Qualify transformed geometry and exact material mapping

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native numerical and image parity is an independent acceptance obligation. |
| Phase / milestones | M2 / M2 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-047](FSPT-047.md), [FSPT-050](FSPT-050.md), [FSPT-053](FSPT-053.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_device_surface_acceptance.py
2. tests/acceptance/blender_fspt_device_consumer_acceptance.py
3. tests/acceptance/blender_fspt_device_bridge_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend existing native parity fixtures with identity/translated/rotated/reflected/nonuniform geometry and distinct emissive per-triangle materials.
3. Capture GPU and evaluated arrays from the same source/build and declared correspondence, then render both through the supported diagnostic shader subset.
4. Reject bad correspondence and retain raw arrays, exact source receipts and matched image pairs.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. Positions differ by at most 1e-6 m absolute with zero relative tolerance.
2. Indices and material mapping are exact after the declared stable correspondence.
3. Normals differ by at most 0.1 degrees and every diagnostic material region matches its evaluated reference.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify transformed geometry and exact material mapping implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-054/transform-material-parity.json
2. artifacts/fspt-execution/FSPT-054/matched-arrays.npz
3. artifacts/fspt-execution/FSPT-054/gpu.exr
4. artifacts/fspt-execution/FSPT-054/evaluated.exr
5. artifacts/fspt-execution/FSPT-054/comparison.png
6. artifacts/fspt-execution/FSPT-054/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:geometry-parity
4. native:gpu

**Negative control:** Swap material assignments and apply a duplicate transform in separate controls; both are detected for the intended reason.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
