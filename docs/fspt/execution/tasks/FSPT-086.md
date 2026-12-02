# FSPT-086 — Implement the qualified shared-image ownership adapter

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | External-memory and graphics synchronization require FD implementation/review. |
| Phase / milestones | M4/M5 / M4, M5 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-083](FSPT-083.md), [FSPT-075](FSPT-075.md), [FSPT-076](FSPT-076.md) |
| Advisory effort | [90, 190] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A supported shared-RGBA transport candidate exists on the actual selected Blender graphics backend and is explicitly selected for conditional qualification.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. PROPOSED:fluidSim_warp_blender51/fspt/display_transport.py
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. fluidSim_warp_blender51/fspt/async_backend.py
4. tests/render/test_fspt_engine_boundary.py
5. tests/render/test_fspt_stream_retirement.py

## Work steps

1. Implement only the handle/fence contract proved by the selected feasibility probe, behind the explicit transport selection boundary.
2. Separate renderer completion from graphics completion and retain source images/imports/handles through their respective last readers.
3. Add wrong adapter, format mismatch, failed import, fence loss, resize, backend switch and teardown controls using the existing failure framework.

## Proven completion gate

1. No graphics resource is reused after CUDA completion alone.
2. Replacement/retired shared images remain bounded and fully accounted.
3. Unsupported import/backend states retain an explicit diagnosed fallback rather than a GPU-only claim.

## Outputs

1. Implement the qualified shared-image ownership adapter implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-086/shared-image-owner-controls.json
2. artifacts/fspt-execution/FSPT-086/transport-selection-contract.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/fspt/async_backend.py
3. file:fluidSim_warp_blender51/fspt/display_transport.py
4. file:tests/render/test_fspt_engine_boundary.py
5. file:tests/render/test_fspt_stream_retirement.py
6. source:blender-engine
7. source:image-transport

**Negative control:** Complete CUDA rendering while delaying graphics completion, then request reuse; the adapter must refuse reuse.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
