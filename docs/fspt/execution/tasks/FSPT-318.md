# FSPT-318 — Verify the established solver release budget remains unchanged

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | FSPT has an independent overhead contract and cannot consume existing solver exceptions. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-315](FSPT-315.md) |
| Advisory effort | [30, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Pinned tools/performance_budget.py and tools/benchmark_versions.py, release4.0.1 reference identity and owned exception policy.

## Files / inspected seams

1. tools/performance_budget.py
2. tools/benchmark_versions.py
3. tests/gate/test_performance_budget.py
4. tests/gate/test_performance_evidence_integrity.py
5. tests/perf/test_benchmark_versions.py

## Work steps

1. Read exact current reference commits and workload policy; compare against the frozen requirements without changing threshold/reference files.
2. Run existing benchmark/budget/evidence-integrity controls covering raw trials, provenance, protected settings, contamination and early stop.
3. Verify four frozen workloads, frames1–48, eight trials/variant in alternating ABBA/BAAB blocks and only the existing guarded four-trial/0.06 early-stop rule.
4. Bind the native measurement requirement to the later full normal gate, whose original raw receipts are checked under FSPT-427 and FSPT-426; avoid a duplicate optional native budget run.

## Proven completion gate

1. Release4.0.1 references, ≤1.05 host-time ratio, residual ≤1.10 and owned Multigrid6.0 exception remain exactly preserved.
2. Protected populations/sources/accuracy/intended-change/rigid-coupling policies are unchanged.
3. Missing/contaminated/mismatched trials reject; FSPT D/A≤1.05 does not inherit any solver-change allowance.

## Outputs

1. existing-release-budget-audit.json

## Evidence to submit

1. existing-release-budget-audit.json
2. budget-focused-pytest.txt
3. native-budget-required-coverage.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §2
2. tests/render/fixtures/fspt_acceptance_contract_v1.json existing_release_gate
3. AGENTS.md — Verified workflows

## Shared resource locks

1. performance-budget-read

**Negative control:** Supply incomplete ABBA/BAAB trials or change a protected setting/reference; existing evidence controls must reject it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
