# FSPT-179 — Qualify rigid and topology-changing Final motion blur

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Endpoint/centroid/energy measurements and real remeshing are required native evidence. |
| Phase / milestones | P4 / P4, P5 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-168](FSPT-168.md), [FSPT-173](FSPT-173.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–240 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-130 approved ownership contract and FSPT-173 sample records
4. Existing native runner with adequate measured reservation

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tests/render/test_fspt_camera.py
3. tools/gate/fspt_contract.py
4. tests/render/fixtures/fspt_acceptance_contract_v1.json
5. tests/acceptance/blender_cache_export_pipeline.py

## Work steps

1. Freeze 24 Hz, centered shutter 0.5 frames, 2.4 m/s known motion and 10 m orthographic width with independent analytic/reference trajectories.
2. Generate converged same-build reference images and render the actual Final shutter-sampling route.
3. Measure blur endpoints, centroid and integrated energy; add real owned fluid births/deaths/remeshing samples.
4. Retain time-sample source stamps, raw images, original visual evidence and proof that render callbacks did not step the solver.

## Proven completion gate

1. Blur endpoint position error <=0.5 pixel; centroid error <=0.25 pixel; integrated-energy relative error <=0.02.
2. All fluid shutter samples have valid owner/source/cache/time identities and topology transitions retain actual geometry.
3. Missing samples fail; no latest-only frame substitution, index interpolation or post-image blur is accepted.

## Outputs

1. FSPT-179.motion-blur-proof-manifest.json
2. FSPT-179.endpoint-centroid-energy.json
3. FSPT-179.time-sample-ownership.json

## Evidence to submit

1. FSPT-179 analytic trajectory and converged reference images
2. FSPT-179 raw images and per-time topology/source hashes
3. FSPT-179 no-render-step counters, restoration and terminal lease receipt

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

**Negative control:** Offset the shutter center, drop a birth/death sample or use center-frame geometry for every time; analytic/identity/reference checks must reject.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
