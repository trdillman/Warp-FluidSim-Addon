# FSPT-216 — Review completed instance receipts: integrate the selected native mesh transport into the FSPT source route

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Evidence reconciliation only; each runtime/implementation instance has its own separately claimable gate. |
| Phase / milestones | Conditional gateway and native interop / LG6, M4, M2 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md) |
| Advisory effort | 15–40; no extra native run |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (authorization):** An existing route-decision receipt selects actual FSPT native mesh transport adoption; do not ask again if already authorized.

## Inputs

1. Existing route-decision receipt selecting the supported native mesh route; same-candidate mode-specific HOST/GEO/replay review and frozen producer/capture interfaces.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths
2. fluidSim_warp_blender51/blender/fspt_device_bridge.py
3. fluidSim_warp_blender51/blender/fspt_device_runtime.py
4. fluidSim_warp_blender51/blender/fspt_device_scene.py
5. fluidSim_warp_blender51/fspt/device_scene.py
6. fluidSim_warp_blender51/fspt/surface_pool.py
7. tests/acceptance/blender_fspt_device_bridge_acceptance.py
8. tests/acceptance/blender_fspt_device_surface_acceptance.py

## Work steps

1. Read the current accepted receipt for each required instance and each explicitly selected conditional instance; preserve exact candidate, package, verifier, runtime and profile boundaries.
2. Reconcile the finite instance matrix against the frozen source requirement. Mark unselected alternatives explicitly outside the claim; a missing required result remains open.
3. Submit the matrix and immutable receipt hashes for independent review. Reuse these accepted originals; do not launch another aggregate implementation, native test or soak.

## Proven completion gate

1. Every unconditional required instance is ACCEPTED with original evidence for the same compatible claim/candidate; no missing, failed, blocked, duplicated or stale row is counted.
2. Every route/profile declared selected by the applicable existing decision has its own ACCEPTED instance; unselected conditional rows are explicitly outside the claim.
3. The matrix links exact task IDs, submission/review hashes, source/package/runtime identity and durable originals; no extra runtime run or broader qualification is inferred.

## Outputs

1. Accepted bounded matrix of the independently completed instance receipts.

## Evidence to submit

1. instance-matrix.json
2. instance-receipt-hashes.json
3. matrix-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T8
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C7/C8/C9
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization

## Shared resource locks

None beyond the runbook.

**Negative control:** Remove or substitute one required/selected receipt in a copied matrix. The completeness/identity review must reject the copy while preserving the real evidence.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Conditional instance tasks:** FSPT-279, FSPT-284. The reviewer must reconcile the selected set against existing decision evidence.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
