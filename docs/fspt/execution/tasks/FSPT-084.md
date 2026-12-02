# FSPT-084 — Implement the checked current-ABI RTX loader

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The loader is bounded after contract freeze, but ABI failures require FD review. |
| Phase / milestones | M4 / M4 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-081](FSPT-081.md) |
| Advisory effort | [65, 140] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:fluidSim_warp_blender51/fspt/native_backend.py
2. PROPOSED:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
3. tools/fspt/build_optix_probe.py
4. tests/render/test_fspt_backend_boundary.py

## Work steps

1. Implement the reviewed minimal library loading/version handshake and explicit selected-backend identity in proposed production adapter files.
2. Bind library hash, architecture, ABI, device/context identity and dependency payload; retain fallback availability without silent backend substitution.
3. Extend existing backend-boundary controls for missing library, wrong ABI/hash/device and failed initialization cleanup.

## Proven completion gate

1. A wrong or missing native payload produces an explicit unsupported/error result before allocation/dispatch.
2. Successful loader state records actual library/runtime/device identities.
3. No package install or runtime pin mutation is used to bypass ABI incompatibility.

## Outputs

1. Implement the checked current-ABI RTX loader implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-084/rtx-loader-controls.json
2. artifacts/fspt-execution/FSPT-084/native-build-manifest.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/native/fspt_optix_backend.cpp
2. file:fluidSim_warp_blender51/fspt/native_backend.py
3. file:tests/render/test_fspt_backend_boundary.py
4. file:tools/fspt/build_optix_probe.py
5. source:rtx-adapter

**Negative control:** Supply a library with a mismatching handshake/version/hash and verify that no native renderer resource is accepted.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
