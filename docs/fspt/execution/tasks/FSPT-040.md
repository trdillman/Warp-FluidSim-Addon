# FSPT-040 — Aggregate required output demand across consumers

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The change crosses existing output ownership and route policy, requiring frontier integration rather than a local flag change. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-037](FSPT-037.md) |
| Advisory effort | [50, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. fluidSim_warp_blender51/blender/output_publication.py
3. fluidSim_warp_blender51/blender/fspt_device_bridge.py
4. tests/runtime/test_fspt_device_runtime.py
5. tests/cache_io/test_output_publication_visibility.py

## Work steps

1. Trace each existing host-output consumer and distinguish optional FSPT demand from mandatory native, modifier, exporter and other-view demand.
2. Extend the existing demand owner to derive materialization requirements from the union of active consumers and required channels.
3. Add subscription, withdrawal, duplicate view and missing-channel controls without transferring output policy into the renderer.

## Proven completion gate

1. Adding or removing one FSPT view cannot suppress another consumer requirement.
2. Required modifiers, attributes, native outputs and exports retain host demand.
3. With no consumer, FSPT does not request optional capture or surfacing.

## Outputs

1. Aggregate required output demand across consumers implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-040/consumer-demand-matrix.json
2. artifacts/fspt-execution/FSPT-040/demand-regressions.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_bridge.py
2. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. file:fluidSim_warp_blender51/blender/output_publication.py
4. file:tests/cache_io/test_output_publication_visibility.py
5. file:tests/runtime/test_fspt_device_runtime.py
6. source:output-publication

**Negative control:** Withdraw one of two views while a mandatory native-output consumer remains; host materialization must remain required.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
