# FSPT-183 — Qualify frozen splash, sheets, filaments and surface-wave detail

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Thin-feature recall and precision must survive actual geometry, materials and robust offsets. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-132](FSPT-132.md), [FSPT-156](FSPT-156.md), [FSPT-175](FSPT-175.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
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
4. tests/acceptance/blender_fspt_device_surface_acceptance.py

## Work steps

1. Freeze the splash/sheet geometry, Surface Waves/Sheet Detail output and independent feature/ordinary masks at native 1920×1080.
2. Generate converged references and qualify only features >=2 pixels wide with contrast >=0.02.
3. Render the candidate through the declared route with translated/nonuniform/reflected and modifier-fallback cases.
4. Measure precision, recall and radiance error inside the feature mask using one-pixel registration tolerance.

## Proven completion gate

1. Precision and recall each have 99% lower bound >=0.95; candidate overcoverage cannot compensate for missing detail.
2. Evaluated/GPU route data reuse core parity records with positions <=1e-6 m, normals <=0.1 degrees and exact topology/material mapping.
3. Thin silhouettes/highlights remain in raw output, not merely a postprocessed image.

## Outputs

1. FSPT-183.thin-feature-proof-manifest.json
2. FSPT-183.coverage-and-radiance-metrics.json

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

**Negative control:** Dilate silhouettes or remove thin filaments while preserving gross pixel area; independent precision and recall controls must reject them.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
