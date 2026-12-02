# FSPT-133 — Freeze light records and intensity-unit conversion

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Blender light semantics and shader units must be explicit before individual light implementations. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-127](FSPT-127.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/backend.py
4. tests/render/test_fspt_material_translation.py
5. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Record certified point/sun/spot/area energy, color, shape, transform and normalization behavior used by required scenes.
2. Define the renderer's owned light records and documented unit conversions with analytic reference fixtures.
3. Add finiteness/range and radiance-identity controls for all required light inputs.
4. Preserve constant Background and emissive-material P1 controls while exposing no unsupported light as qualified.

## Proven completion gate

1. Each required light type has an explicit unit mapping, finite bounds and independent energy fixture.
2. Light edits change radiance identity without geometric reconstruction unless geometry actually changes.
3. No guessed current Blender API signature or hidden intensity scale is used.

## Outputs

1. FSPT-133 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-133.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-133.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. contract:lighting-interface
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/fspt/backend.py
4. file:fluidSim_warp_blender51/fspt/contracts.py
5. file:tests/acceptance/blender_fspt_optical_acceptance.py
6. file:tests/render/test_fspt_material_translation.py
7. writer:appearance-scene
8. writer:fspt-backend
9. writer:fspt-contracts

**Negative control:** Apply a factor-of-pi or distance-unit error to a light conversion; its analytic fixture must fail.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
