# FSPT-167 — Implement Final thin-lens depth of field

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Lens-ray sampling changes camera identity and estimator behavior and requires analytic correctness. |
| Phase / milestones | P4 / P4, P5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-128](FSPT-128.md), [FSPT-164](FSPT-164.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_camera.py
5. tests/render/test_fspt_sampling.py

## Work steps

1. Freeze the certified camera inputs needed for Final thin-lens sampling; retain the supported perspective/orthographic baseline and explicit capability diagnostics.
2. Add independent lens/focus geometry and circular-aperture sampling controls before removing only the superseded DOF refusal.
3. Implement owned lens parameters and deterministic progressive lens sampling; include all relevant values in the camera key.
4. Verify f-number/focus/lens edits and the pinhole limit without modifying solver state or frozen throughput profiles.

## Proven completion gate

1. Final DOF rays focus at the authored plane and preserve the 50 mm/f1.4/2 m/36 mm fixture semantics.
2. Zero-effect/pinhole limit recovers the qualified camera projection; sampling respects the circular aperture.
3. Frozen throughput profiles still disable DOF explicitly; enabling it is a distinct required Final capability.

## Outputs

1. FSPT-167 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-167.result.json: candidate, verifier, commands, terminal outcomes and controls
2. FSPT-167.review.md: independent review and finding disposition

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/render/test_fspt_camera.py
5. file:tests/render/test_fspt_sampling.py
6. writer:appearance-scene
7. writer:fspt-contracts
8. writer:fspt-integrator

**Negative control:** Ignore focus distance or sample a square aperture while claiming circular; lens-geometry and aperture-distribution controls must fail.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
