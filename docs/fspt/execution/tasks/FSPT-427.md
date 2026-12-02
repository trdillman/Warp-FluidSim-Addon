# FSPT-427 — Independently verify native solver, cache and export preservation receipts

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Shared solver/output ownership must remain intact under integrated rendering and export. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-426](FSPT-426.md) |
| Advisory effort | [45, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact full normal-gate raw child receipts and required regression map from FSPT-423; no second optional native run.

## Files / inspected seams

1. tests/acceptance/blender_cache_export_pipeline.py
2. tests/acceptance/blender_cache_vdb_export_acceptance.py
3. tests/acceptance/blender_alembic_export_acceptance.py
4. tests/acceptance/blender_usd_export_acceptance.py
5. tests/acceptance/blender_memory_safety_gate.py
6. tests/acceptance/blender_handler_persistence_gate.py
7. tests/acceptance/blender_simulation_admission_acceptance.py
8. tests/acceptance/blender_fspt_device_consumer_acceptance.py
9. tools/performance_budget.py

## Work steps

1. Inspect the native receipts produced by FSPT-426 for solver/source/surface/whitewater evolution, other consumers, playback/cache and independent Production Bake.
2. Verify public VDB/Alembic/USD/geometry/cache export, source-frame mapping, cancel/resume and frame/state restoration results required by the changed scope.
3. Check zero renderer-triggered solver steps, simulation-admission ownership and all-reader/source-copy lifetime controls on the exact candidate.
4. Validate release4.0.1 raw budget trials, accuracy/protected settings and contamination/provenance against FSPT-318; do not rerun unaffected lanes merely for bookkeeping.

## Proven completion gate

1. All mandatory native preservation cases have exact invocation-bound passing results from the full gate.
2. Existing budget uses the frozen four workloads, frames1–48, ABBA/BAAB/owned early-stop and accuracy policy without FSPT borrowing exceptions.
3. No required cache/export/solver lane is replaced by a host test, generic marker or another candidate’s receipt.

## Outputs

1. native-preservation-review.json

## Evidence to submit

1. native-preservation-review.json
2. native-regression-child-index.json
3. release-budget-raw-audit.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C10/C14; Release acceptance
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §1–2; §8–9
3. AGENTS.md — Architecture ownership; Verified workflows

## Shared resource locks

1. independent-lifecycle-review

**Negative control:** Remove a required export or source-frame/native-consumer receipt from a copied manifest; preservation acceptance fails.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
