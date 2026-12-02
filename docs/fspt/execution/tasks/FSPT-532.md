# FSPT-532 — Applicable existing geometry/cache/VDB/Alembic/USD and state-restoration regressions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The delivered package must exercise actual pass semantics and full sequences through independent readers. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-432](FSPT-432.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "windows_x64",
  "case": "geometry_cache_regressions"
}
```

## Inputs

1. Exact acceptance runners implemented by appearance/export owners, frozen references and independent readers.
2. Execute only this named instance: {"case": "geometry_cache_regressions", "platform": "windows_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_acceptance.py
2. tests/acceptance/blender_cache_export_pipeline.py
3. tests/acceptance/blender_cache_vdb_export_acceptance.py
4. tests/acceptance/blender_alembic_export_acceptance.py
5. tests/acceptance/blender_usd_export_acceptance.py
6. tools/gate/fspt_evidence.py
7. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
8. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Verify exact installed candidate and run applicable existing geometry/cache/VDB/Alembic/USD production export regressions through their public entry points.
2. Check authoritative cache validation, exact source-frame mapping, owned Production Bake and protected source/output consumers.
3. Verify cancel/resume, state restoration and legacy metadata behavior; do not invent missing legacy SDF origins.
4. Retain real exported artifacts and validator/terminal evidence for these preservation routes only.

## Proven completion gate

1. Each required geometry/cache/VDB/Alembic/USD route passes its actual installed native regression and independent readback where applicable.
2. Cache/source identity, bake authority, existing consumers and frame/state restoration remain correct; no renderer duplicates solver steps.
3. Optional new cache metadata does not fabricate values for legacy data, and no unsupported route is silently substituted.
4. All mandatory preservation results are unique, complete and candidate-bound.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Applicable existing geometry/cache/VDB/Alembic/USD and state-restoration regressions.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-534_geometry_cache_regressions/geometry-cache-preservation-result.json
2. FSPT-534_geometry_cache_regressions/exported-artifact-manifest.json
3. FSPT-534_geometry_cache_regressions/cache-source-frame-validation.json
4. FSPT-534_geometry_cache_regressions/state-restoration.json
5. FSPT-534_geometry_cache_regressions/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6–9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json export/quality/required_product_compatibility
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. owned-export-output
4. private-installation
5. windows-blender-owned-job

**Negative control:** Use existing corrupt-cache/wrong-source-frame/failed-output controls; reject intended bad inputs without damaging an already committed valid export.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
