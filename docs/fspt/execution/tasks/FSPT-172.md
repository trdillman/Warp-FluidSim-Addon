# FSPT-172 — Qualify the frozen Final depth-of-field fixture

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Actual native point-spread measurements must establish the camera endpoint beyond ray-model tests. |
| Phase / milestones | P4 / P4, P5 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-167](FSPT-167.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-129 reference/uncertainty adapters
4. Existing owned native runner and measured startup/execution/drain reservation

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tests/render/test_fspt_camera.py
3. tools/gate/fspt_contract.py
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Freeze targets at 1,2,4 m with a 50 mm lens, f1.4, focus 2 m, sensor 36 mm and circular aperture, keeping native pixel dimensions explicit.
2. Derive independent thin-lens image-distance/circle-of-confusion predictions and converged same-build Cycles point-spread references.
3. Render Final DOF on the actual CUDA route and measure target diameter and focus behavior with retained raw images.
4. Record exact camera/source/runtime/profile and compare enabled/disabled controls.

## Proven completion gate

1. Circle-of-confusion absolute diameter error <=0.5 pixel.
2. For reference circles >=2 pixels, relative diameter error <=5%.
3. The 2 m target is in focus and near/far targets agree with analytic and converged-reference predictions; no post-blur substitution.

## Outputs

1. FSPT-172.dof-proof-manifest.json
2. FSPT-172.circle-of-confusion-metrics.json

## Evidence to submit

1. FSPT-172 analytic predictions and converging Cycles pair
2. FSPT-172 raw Final images, camera/fixture hashes and pixel measurements
3. FSPT-172 command/runtime/lease/terminal receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. writer:appearance-fixtures

**Negative control:** Keep the pinhole rays and post-blur the image uniformly or mis-set focus distance; target-specific point-spread controls must fail.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
