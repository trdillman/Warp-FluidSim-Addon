# FSPT-048 — Join independent channels without clearing host quarantine

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cross-channel correctness and conservative recovery require FD review. |
| Phase / milestones | M2 / M2 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-040](FSPT-040.md), [FSPT-038](FSPT-038.md) |
| Advisory effort | [60, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/surface_publication.py
2. fluidSim_warp_blender51/blender/fspt_device_runtime.py
3. fluidSim_warp_blender51/blender/output_publication.py
4. tests/runtime/test_surface_publication.py
5. tests/runtime/test_fspt_device_runtime.py

## Work steps

1. Declare exactly which scene inputs each device scene requires and retain channel-scoped commit/generation identity.
2. Allow a retained GPU packet past a host-only failure only where that channel is proven irrelevant; otherwise keep the new scene ineligible.
3. Extend late rigid/required-channel failure, particle-only success and host-mutation-quarantine controls for the new route.

## Proven completion gate

1. One successful channel cannot certify another or clear mutable-host quarantine.
2. Required scene-channel failure blocks the candidate even if device arrays are ready.
3. A proven irrelevant host-only failure does not destroy safe renderer-owned GPU resources.

## Outputs

1. Join independent channels without clearing host quarantine implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-048/channel-join-controls.json
2. artifacts/fspt-execution/FSPT-048/quarantine-transition-trace.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. file:fluidSim_warp_blender51/blender/output_publication.py
3. file:fluidSim_warp_blender51/blender/surface_publication.py
4. file:tests/runtime/test_fspt_device_runtime.py
5. file:tests/runtime/test_surface_publication.py
6. source:output-publication

**Negative control:** Fail a required scene input after GPU copy completion and then succeed a particle update; the device scene must remain uncommitted.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
