# FSPT-095 — Split tracing into bounded quanta without changing samples

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Changing work decomposition inside a stochastic renderer requires FD algorithmic reasoning. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-076](FSPT-076.md), [FSPT-093](FSPT-093.md) |
| Advisory effort | [90, 190] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. fluidSim_warp_blender51/fspt/async_backend.py
3. fluidSim_warp_blender51/fspt/contracts.py
4. tests/render/test_fspt_sampling.py
5. tests/render/test_fspt_async_backend.py

## Work steps

1. Implement the selected bounded tile/ray-batch subdivision with stable per-pixel/sample RNG and unchanged total scattering-event semantics.
2. Accumulate partial work privately and publish only a complete image at the declared sample count; retain all queues/history inside the existing capacity ledger.
3. Compare split versus unsplit diagnostic traces and add cancel-between-quanta, partial-image and sample-duplication controls.

## Proven completion gate

1. Splitting preserves declared sample/path semantics and unbiased accumulation; no missing/duplicated pixels or samples are counted.
2. Only fully completed images can be displayed or counted as new images.
3. A cancellation boundary exists between quanta without claiming preemption of a running kernel.

## Outputs

1. Split tracing into bounded quanta without changing samples implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-095/quantum-sample-parity.json
2. artifacts/fspt-execution/FSPT-095/split-unsplit-images.npz
3. artifacts/fspt-execution/FSPT-095/partial-completion-controls.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/async_backend.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_async_backend.py
5. file:tests/render/test_fspt_sampling.py
6. source:ray-query
7. source:trace-scheduling

**Negative control:** Drop one tile or repeat a sample range while claiming a completed image; completion/sample accounting must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
