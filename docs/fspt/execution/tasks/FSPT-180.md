# FSPT-180 — Qualify clear/tinted slabs and the water-sphere fixture

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | These canonical fixtures anchor energy, depth dependence and reflection/refraction before aggregate quality runs. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md), [FSPT-169](FSPT-169.md), [FSPT-170](FSPT-170.md), [FSPT-175](FSPT-175.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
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
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Freeze clear/tinted slab thickness, IOR, absorption units, sphere geometry, camera/lights and ordinary masks before candidate rendering.
2. Generate converged same-build Cycles references and independent analytic slab/sphere expectations using FSPT-129.
3. Run the candidate in declared raw/history-off settings and compare normal/grazing/translated cases without changing fixture quality.
4. Retain matched radiance, normals/media traces and original visual evidence with exact source/runtime/route.

## Proven completion gate

1. References satisfy 4096→doubling≤65536 convergence; required masks are nonempty and pre-frozen.
2. Clear versus tinted depth dependence and water reflection/refraction match independent references with no critical optical defect.
3. This fixture result is distinct from full Live/Paused/Final profile qualification; no reduced fixture passes 1080p production.

## Outputs

1. FSPT-180.slab-sphere-proof-manifest.json
2. FSPT-180.raw-reference-and-candidate-artifacts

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

**Negative control:** Reverse one slab boundary or replace depth absorption with a constant tint; the independent energy/reference comparison must reject it.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
