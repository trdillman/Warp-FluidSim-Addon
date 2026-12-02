# FSPT-161 — Propagate animated graph parameters and image edits to radiance identity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Animation crosses Blender evaluation and asynchronous image identity without requiring geometry rebuilds. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-134](FSPT-134.md), [FSPT-143](FSPT-143.md), [FSPT-144](FSPT-144.md), [FSPT-145](FSPT-145.md), [FSPT-153](FSPT-153.md), [FSPT-155](FSPT-155.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. fluidSim_warp_blender51/fspt/viewport.py
4. tests/render/test_fspt_material_translation.py
5. tests/render/test_fspt_viewport.py

## Work steps

1. Create animated/driver-fed material, image reload and nested group input fixtures using the certified evaluated scene.
2. Capture evaluated values at the declared scene boundary and invalidate only incompatible radiance history.
3. Preserve immutable submitted values for delayed old jobs and prevent late results from being relabeled with the new material revision.
4. Run pause/edit/resume and pure-shading geometry-reuse controls.

## Proven completion gate

1. An animated parameter produces correct newly identified radiance while topology/acceleration remain reused for shading-only changes.
2. Old-parameter completions cannot present as the new material state.
3. Renderer callbacks do not step the solver to evaluate animation.

## Outputs

1. FSPT-161 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-161.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-161.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:tests/render/test_fspt_material_translation.py
5. file:tests/render/test_fspt_viewport.py
6. writer:appearance-scene
7. writer:fspt-engine
8. writer:fspt-viewport

**Negative control:** Delay completion, change a nested material parameter and attempt to display the old result under the new revision; reject it.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
