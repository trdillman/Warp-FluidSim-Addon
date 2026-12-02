# FSPT-210 — Regress authoritative cache and geometry export workflows

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | FSPT shot delivery must preserve existing cache, VDB, Alembic and USD behavior and ownership. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-173](FSPT-173.md), [FSPT-206](FSPT-206.md), [FSPT-209](FSPT-209.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 plus existing native suite time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. docs/POST_3_0_VERIFICATION.md and current cache/export ownership rules
4. Exact affected-route inventory and existing certified native runner

## Files / inspected seams

1. fluidSim_warp_blender51/blender/cache_bake.py
2. fluidSim_warp_blender51/blender/playback.py
3. fluidSim_warp_blender51/io/export.py
4. fluidSim_warp_blender51/operator_domains/export.py
5. tests/acceptance/blender_cache_export_pipeline.py
6. tests/cache_io/test_frame_output.py
7. tests/cache_io/test_cache_vdb_export.py
8. tests/cache_io/test_usd_export_capacity.py
9. tests/cache_io/test_source_frame_stamp.py
10. tests/cache_io/test_solver_free_playback.py

## Work steps

1. Inventory the exact existing cache/mesh/VDB/Alembic/USD routes affected by appearance/Final/export changes; read current append/VDB qualification rules before selecting assertions.
2. Run the listed existing host cache/source-stamp/solver-free/export regressions and the admitted native blender_cache_export_pipeline.py through supported routing.
3. Exercise applicable geometry/cache outputs with FSPT disabled and enabled, retaining owner/source identity, channels and frame restoration.
4. Independently reopen representative native outputs with established readers and compare format/content invariants, including optional legacy SDF-origin handling.
5. Record unsupported/unavailable pre-existing routes truthfully without creating new formats or changing cache schema.

## Proven completion gate

1. Authoritative Production Cache Bake remains independent of Output Publication and FSPT rendering.
2. Existing geometry/cache/VDB/Alembic/USD workflows applicable to the change retain their prior semantic and capacity checks.
3. No invented legacy SDF origin, extra solver stepping, silently missing visible channel or changed cache source stamp.
4. Each affected native route has its own successful terminal/readback receipt; untouched routes are justified by traced ownership.

## Outputs

1. FSPT-210.cache-geometry-regression.json
2. FSPT-210.native-export-readback-manifest.json

## Evidence to submit

1. FSPT-210 host regression commands/exits and native pipeline terminal receipt
2. FSPT-210 independent output readback and source/frame/channel comparison
3. FSPT-210 unchanged bake/playback ownership and restoration evidence

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. export:owned-regression-output
2. native:blender
3. native:gpu
4. native:windows-gpu
5. owner:playback-cache-interface

**Negative control:** Attempt to export a stale/mismatched cache frame, fabricate a missing legacy origin or make FSPT render trigger a bake; established controls must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
