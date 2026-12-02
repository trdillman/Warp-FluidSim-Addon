# FSPT-076 — Reuse bounded image and history storage across quanta

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Persistent storage is bounded integration with significant lifetime implications, requiring FD review. |
| Phase / milestones | M3/M5 / M3, M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-075](FSPT-075.md) |
| Advisory effort | [55, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/async_backend.py
2. fluidSim_warp_blender51/fspt/backend.py
3. fluidSim_warp_blender51/fspt/viewport.py
4. tests/render/test_fspt_async_backend.py
5. tests/render/test_fspt_viewport.py

## Work steps

1. Extend persistent image/history storage to in-place radiance-history reset with bounded growth and per-view ownership.
2. Keep old transfer/display readers safe during resize or replacement and account their retained capacity.
3. Add unchanged draw, same-size reset, grow/shrink, multiple-view and transfer-in-progress controls.

## Proven completion gate

1. Same-size history reset and repeated samples do not allocate new image storage.
2. Resize never reuses buffers still read by transfer/display.
3. Capacity and current active dimensions remain distinct and bounded.

## Outputs

1. Reuse bounded image and history storage across quanta implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-076/image-history-reuse-controls.json
2. artifacts/fspt-execution/FSPT-076/image-allocation-counters.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/async_backend.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_async_backend.py
5. file:tests/render/test_fspt_viewport.py
6. source:image-storage

**Negative control:** Resize while the prior image is held for transfer; early reuse must be rejected while a later completed transfer permits reuse.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
