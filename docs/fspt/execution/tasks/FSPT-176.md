# FSPT-176 — Qualify water-in-glass, air bubbles and overlapping media

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Nested-boundary correctness needs real native path evidence beyond a medium-state unit model. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md), [FSPT-169](FSPT-169.md), [FSPT-170](FSPT-170.md), [FSPT-129](FSPT-129.md), [FSPT-159](FSPT-159.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–240 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Existing owned certified native runner, private profile/extensions and storage hooks
4. FSPT-129 reference/mask/statistical adapters; immutable fixture recipe and independent seed groups

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tests/acceptance/blender_fspt_acceptance.py
3. tools/gate/fspt_contract.py

## Work steps

1. Freeze nested glass/water/air-bubble and required overlapping-media fixtures with known boundary membership.
2. Build converged same-build references and independent per-ray transition expectations before candidate comparison.
3. Render entering/exiting, translated/reflected and bubble-background cases through the actual CUDA route.
4. Compare path transitions and raw radiance; retain the selected whitewater-bubble versus dielectric-cavity distinction.

## Proven completion gate

1. Every required boundary transition uses the correct incident/transmitted medium; no default-to-air shortcut.
2. Nested geometry produces no unexplained dark holes, energy duplication or invented TIR leakage.
3. All requested overlap rows have actual native evidence and unresolved geometry ambiguity remains blocked.

## Outputs

1. FSPT-176.nested-media-proof-manifest.json
2. FSPT-176.boundary-traces-and-raw-images

## Evidence to submit

1. Per-task fixture/generator/material/camera/light/mask SHA256 manifest
2. Per-task original Cycles converging pair, raw linear FSPT arrays/EXR and unedited screenshots
3. Per-task reference/candidate/control metrics with 99% intervals and terminal native/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. writer:appearance-fixtures

**Negative control:** Force the inner-water exit to air or remove an air cavity while preserving object counts; optical/transition evidence must reject it.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
