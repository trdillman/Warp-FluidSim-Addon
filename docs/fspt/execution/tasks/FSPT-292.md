# FSPT-292 — Freeze the 4000000-triangle fixed fixture

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Deterministic fixture generation is bounded once geometry and quality requirements are fixed. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-289](FSPT-289.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "triangles": 4000000,
  "count_tolerance": 0.05
}
```

## Inputs

1. Independent geometry/camera/material fixture requirements and required 250k/1M/4M triangle counts.
2. Execute only this named instance: {"count_tolerance": 0.05, "triangles": 4000000}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. PROPOSED: tools/fspt/build_qualification_fixtures.py
2. PROPOSED: tests/render/test_fspt_workload_fixtures.py
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Use the reviewed deterministic generator to construct only this 4000000-triangle fixed fixture with required meaningful optical regions.
2. Count the actual initial triangles and bind this fixture’s geometry/camera/material/light/scale/screen-coverage identity.
3. Verify repeatable generation and hash the generator revision and resulting geometry/settings before candidate timing.
4. Freeze this artifact and its own manifest; a larger or smaller sibling does not substitute.

## Proven completion gate

1. This fixture has 3800000–4200000 initial triangles inclusive (within5% of exactly4000000).
2. This fixture’s deterministic geometry/settings/camera and generator identity are frozen and independently inspectable.
3. Required optical regions remain meaningful; a missing/infeasible fixture stays Blocked/Failed rather than being relabeled.

## Outputs

1. One independently reviewable result for this exact instance: Freeze the 4000000-triangle fixed fixture.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. fixed-4000000-fixture-manifest.json
2. fixed-4000000-counts-and-reproducibility.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 6

## Shared resource locks

1. file:tests/render/test_fspt_workload_fixtures.py
2. file:tools/fspt/build_qualification_fixtures.py
3. performance-fixture-writer

**Negative control:** Label a geometry count outside[3800000,4200000] as this 4000000-triangle tier; it must reject even if the count matches a sibling tier.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
