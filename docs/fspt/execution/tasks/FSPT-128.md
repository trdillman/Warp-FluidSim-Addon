# FSPT-128 — Verify camera shift, pixel aspect and animated transforms

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | These camera projection features are bounded by independent ray/image geometry. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. tests/render/test_fspt_camera.py
4. tests/acceptance/blender_fspt_edge_acceptance.py

## Work steps

1. Create perspective and orthographic fixtures with camera shift, non-square pixels, focal changes and evaluated animation.
2. Compare primary-ray projection against independent analytic/calibrated target positions in the certified build.
3. Fix only demonstrated projection/capture gaps while preserving historical perspective/orthographic behavior.
4. Bind all camera-affecting values to image identity and check delayed result invalidation.

## Proven completion gate

1. Required shift/aspect/animation semantics match the certified camera reference at the frozen fixture precision.
2. Camera edits change camera/radiance identity without rebuilding unchanged geometry.
3. No camera evaluation path advances simulation.

## Outputs

1. FSPT-128 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-128.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-128.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:tests/acceptance/blender_fspt_edge_acceptance.py
4. file:tests/render/test_fspt_camera.py
5. writer:appearance-scene

**Negative control:** Ignore shift or reuse a camera digest after focal/transform animation; projected target and stale-result controls must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
