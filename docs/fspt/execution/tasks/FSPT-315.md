# FSPT-315 — Extend executable contract rejection controls for real trial records

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The pure evaluator must reject malformed proofs while retaining its limited claim scope. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-297](FSPT-297.md), [FSPT-309](FSPT-309.md), [FSPT-310](FSPT-310.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Actual raw-record schema and frozen contract/profile/reference/mask bindings.

## Files / inspected seams

1. tools/gate/fspt_contract.py
2. tests/render/test_fspt_acceptance_contract.py
3. PROPOSED: tests/perf/test_fspt_joint_runner.py

## Work steps

1. Extend existing host controls at tools/gate/fspt_contract.py and tests/render/test_fspt_acceptance_contract.py for the real adapter records.
2. Exercise missing lanes/output, wrong order/counts, repeated geometry/pixels, wrong epochs/timestep/quality/demand and nonfinite clocks.
3. Exercise unconverged/late references, inadequate uncertainty, empty masks, incomplete VRAM and missing actual presentation identity.
4. Run the focused contract tests and verify exact recomputed nearest-rank p95, wall/tail ratios, fresh throughput, age and memory limits.

## Proven completion gate

1. Positive frozen records pass calculation and every intentionally invalid record rejects for its intended reason.
2. p95 uses sorted index ceil(0.95*N)-1; no interpolated percentile or average substitution.
3. Output scope remains contract_evaluation_only and does not claim native execution, installation, authenticity or independent review.

## Outputs

1. joint-evaluator-controls.json

## Evidence to submit

1. joint-evaluator-controls.json
2. focused-pytest-output.txt
3. negative-record-manifest.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json claim_boundary
3. tests/render/test_fspt_acceptance_contract.py

## Shared resource locks

1. performance-verifier-writer

**Negative control:** Delete lane C, reuse one geometry/pixel identity and falsify state-ready time in separate copies; each yields its named rejection.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
