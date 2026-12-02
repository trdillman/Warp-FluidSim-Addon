# FSPT-097 — Coalesce pending states while completing useful work

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Freshness versus starvation is a causal scheduling problem; FD implementation/review is appropriate. |
| Phase / milestones | M5 / M5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-056](FSPT-056.md), [FSPT-093](FSPT-093.md), [FSPT-095](FSPT-095.md), [FSPT-096](FSPT-096.md) |
| Advisory effort | [65, 135] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/viewport.py
2. fluidSim_warp_blender51/fspt/scheduler.py
3. fluidSim_warp_blender51/blender/fspt_device_runtime.py
4. tests/render/test_fspt_viewport.py
5. tests/render/test_fspt_device_async.py

## Work steps

1. Extend existing latest-pending behavior to new channel/asset/deadline identities while keeping only one immutable pending descriptor per view.
2. Drop obsolete pending work before capture/copy/build but allow useful eligible current work to finish instead of restarting on every publication.
3. Add high-rate publication, delayed current completion, repeated supersession and source-retirement controls.

## Proven completion gate

1. Per-view pending metadata never exceeds one descriptor and contains no producer pointer.
2. Obsolete candidates are discarded before expensive optional work.
3. A continuously changing valid source still produces completed eligible images; newer publications alone do not cause perpetual restart.

## Outputs

1. Coalesce pending states while completing useful work implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-097/latest-pending-saturation-controls.json
2. artifacts/fspt-execution/FSPT-097/completed-versus-skipped-states.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/fspt/scheduler.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_device_async.py
5. file:tests/render/test_fspt_viewport.py
6. source:device-arbiter
7. source:viewport-lifecycle

**Negative control:** Publish faster than tracing for a bounded sequence and check that a restart-on-every-publication implementation is rejected as starvation.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
