# FSPT-173 — Integrate topology-changing fluid shutter samples without index correspondence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Real-fluid motion blur must honor births/deaths and sample ownership while staying within resource bounds. |
| Phase / milestones | P4 / P4, P5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-130](FSPT-130.md), [FSPT-168](FSPT-168.md), [FSPT-123](FSPT-123.md) |
| Advisory effort | 120–240 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/render.py
2. fluidSim_warp_blender51/blender/playback.py
3. fluidSim_warp_blender51/blender/cache_bake.py
4. fluidSim_warp_blender51/blender/fspt_scene.py
5. fluidSim_warp_blender51/fspt/contracts.py
6. fluidSim_warp_blender51/fspt/final_handoff.py
7. tests/render/test_fspt_final_handoff_lifetime.py

## Work steps

1. Use the approved exact-sample provider from FSPT-130 to obtain independent owned geometry at each required shutter time.
2. Consume and retire complete topology/material/attribute snapshots sequentially or through the already qualified bounded policy.
3. Add birth/death/equal-count-changed-connectivity cases and preserve each sample's source/cache/time identity.
4. Test unavailable samples, cancellation and delayed readers while preserving public frame restoration and independent bake.

## Proven completion gate

1. Topology births/deaths are represented by their actual time-sample geometry; no vertex-index interpolation across remeshing.
2. Two total geometry slots including retired generations and existing Final arbiter/lifetime rules remain enforced.
3. Render callbacks perform no solver step/reset/bake; exact sample unavailability is explicit failure.

## Outputs

1. FSPT-173 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-173.result.json: candidate, verifier, commands, terminal outcomes and controls
2. FSPT-173.review.md: independent review and finding disposition

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/cache_bake.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/blender/playback.py
4. file:fluidSim_warp_blender51/blender/render.py
5. file:fluidSim_warp_blender51/fspt/contracts.py
6. file:fluidSim_warp_blender51/fspt/final_handoff.py
7. file:tests/render/test_fspt_final_handoff_lifetime.py
8. owner:playback-cache-interface
9. writer:appearance-scene
10. writer:final-handoff
11. writer:fspt-contracts

**Negative control:** Pair equal-count meshes with permuted connectivity and attempt interpolation, retire a sampled buffer early or fabricate a missing subframe; all controls must fail.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
