# FSPT-081 — Freeze the conditional RTX product adapter boundary

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Native ABI, ownership and product scope require FD architecture and review. |
| Phase / milestones | M4 / M4 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-038](FSPT-038.md), [FSPT-064](FSPT-064.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_p0_runtime_acceptance.py
2. tests/acceptance/native/fspt_optix_probe.cpp
3. tests/acceptance/native/fspt_optix_probe.cu
4. tools/fspt/build_optix_probe.py
5. fluidSim_warp_blender51/fspt/contracts.py

## Work steps

1. Read the retained current-ABI hit/miss probe and distinguish its historical bounded success from the missing product adapter.
2. Define the selected native library ABI, CUDA context/device/stream ownership, geometry/update contract and launch/result layout without changing runtime pins.
3. Bind exact dependency source/license/distribution inputs and define explicit software-BVH fallback; record the scope decision before implementation.

## Proven completion gate

1. The adapter targets Blender 5.2.0 build fbe6228777e7, bundled Python 3.13.13 and Warp 1.19.0 without substituting cp312 dependencies.
2. Geometry, source identity, bounded scheduling and output semantics remain the shared contracts.
3. Required source/dependency identities and distribution obligations are concrete; missing ones block the candidate.

## Outputs

1. Freeze the conditional RTX product adapter boundary implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-081/rtx-adapter-contract.json
2. artifacts/fspt-execution/FSPT-081/native-dependency-license-manifest.json
3. artifacts/fspt-execution/FSPT-081/rtx-scope-decision.md

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#backend-decision
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#prioritized-engineering-milestones
3. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#decision-and-alternatives

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/contracts.py
2. file:tests/acceptance/blender_fspt_p0_runtime_acceptance.py
3. file:tests/acceptance/native/fspt_optix_probe.cpp
4. file:tests/acceptance/native/fspt_optix_probe.cu
5. file:tools/fspt/build_optix_probe.py
6. interface:rtx-adapter

**Negative control:** Present the historical triangle probe or an incompatible Python wheel as product compatibility proof; the decision rejects it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
