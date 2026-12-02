# FSPT-139 — Preserve truthful preview diagnostics and Final refusal for unresolved content

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | A narrow contract can prove unsupported content cannot silently disappear or be substituted. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-131](FSPT-131.md) |
| Advisory effort | 45–90 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/blender/fspt_engine.py
3. tests/render/test_fspt_material_translation.py
4. tests/render/test_fspt_failures.py
5. tests/acceptance/blender_fspt_edge_acceptance.py

## Work steps

1. Map each unresolved required material/world/geometry row to a diagnostic containing owner, node/channel and unsupported semantic.
2. Keep experimental preview warnings visible while preventing them from being recorded as compatibility success.
3. Make Final/export reject required unsupported content before publishing a finished file unless an explicit existing artist-selected approximation is bound.
4. Update only refusal tests superseded by verified implementation; preserve all remaining guards.

## Proven completion gate

1. Required unsupported content never yields a successful silent generic-water render or omitted visible channel.
2. Final output directory remains free of falsely completed files on refusal.
3. A documented approximation choice records its identity and scope and does not masquerade as exact support.

## Outputs

1. FSPT-139 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-139.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-139.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_engine.py
2. file:fluidSim_warp_blender51/blender/fspt_scene.py
3. file:tests/acceptance/blender_fspt_edge_acceptance.py
4. file:tests/render/test_fspt_failures.py
5. file:tests/render/test_fspt_material_translation.py
6. writer:appearance-scene
7. writer:fspt-engine

**Negative control:** Connect an unresolved node or request an unsupported visible channel and attempt Final output; require a named error and no completed export.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
