# FSPT-424 — Wire mandatory native optics, export and joint results into the existing gate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A generic gate PASS must be impossible when required new feature receipts are absent. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-423](FSPT-423.md), [FSPT-315](FSPT-315.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Required capability map, real appearance/export runner paths supplied by their owners and frozen joint runner/evaluator interface.

## Files / inspected seams

1. tools/run_production_gate.py
2. tools/gate/qualification.py
3. tools/gate/fspt_evidence.py
4. tests/gate/test_production_gate_coverage.py
5. tests/gate/test_production_gate_truthfulness.py
6. tests/gate/test_production_gate_semantics.py
7. tests/gate/test_fspt_report_gate.py
8. tests/gate/test_fspt_invocation_binding.py

## Work steps

1. Add failing controls for absent/failed/skipped/duplicate/wrong-candidate native appearance, Final-camera, pass/alpha/color, sequence/resume and joint-performance results.
2. Extend the existing production inventory and manifest to invoke/bind the real accepted runners with exact product/verifier/fixture/package/runtime identity.
3. Require native provenance and independent-reader evidence around contract_evaluation_only results; do not introduce a parallel release framework.
4. Preserve storage hooks, automatic broker routing, existing solver/cache/demo budgets and truthful terminal return-code evaluation.
5. Run focused production-gate coverage, truthfulness, semantic, FSPT report and invocation-binding tests.

## Proven completion gate

1. Removing any mandatory feature receipt prevents the final full-pass result.
2. Mismatched candidate/runtime/package or reused/altered/duplicate child evidence is rejected.
3. A contract evaluator PASS cannot replace native authenticity, public export semantics, installed delivery or reviews.
4. All existing mandatory storage/runtime/GUI/performance requirements remain wired and unchanged.

## Outputs

1. production-gate-coverage.diff
2. production-gate-rejection-controls.json

## Evidence to submit

1. production-gate-coverage.diff
2. production-gate-rejection-controls.json
3. focused-gate-pytest.txt

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Concrete release-gate gap; Requirement-to-test map
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §9
3. AGENTS.md — Active local development workflow

## Shared resource locks

1. file:tests/gate/test_fspt_invocation_binding.py
2. file:tests/gate/test_fspt_report_gate.py
3. file:tests/gate/test_production_gate_coverage.py
4. file:tests/gate/test_production_gate_semantics.py
5. file:tests/gate/test_production_gate_truthfulness.py
6. file:tools/gate/fspt_evidence.py
7. file:tools/gate/qualification.py
8. file:tools/run_production_gate.py
9. production-gate-writer

**Negative control:** Feed an otherwise passing manifest with no native ten-pass, Final-camera, 240-frame or joint-native proof in four separate controls; each fails the named mandatory coverage gate.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
