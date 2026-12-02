# FSPT-425 — Run the complete final-source host regression suite

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The integrated candidate requires the complete host regression boundary after final wiring. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-424](FSPT-424.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md) |
| Advisory effort | [30, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen final product/verifier tree and actual supported host-test environment; prior 4974-pass checkpoint is historical source evidence only.

## Files / inspected seams

1. tools/run_production_gate.py
2. tests/render/test_fspt_acceptance_contract.py
3. tests/gate/test_production_gate_truthfulness.py
4. fluidSim_warp_blender51/tests/test_release_identity.py
5. fluidSim_warp_blender51/tests/test_local_release_checks.py
6. AGENTS.md

## Work steps

1. Verify exact source/dirty disposition and test environment against the frozen candidate before collecting results.
2. Run python -m pytest -q with the existing full repository configuration and retain complete terminal output, test IDs, failures and skip reasons.
3. Classify source-only versus native/installed requirements using FSPT-423; do not let a mock/host pass certify native behavior.
4. Bind source results to the immutable tree and stop optional duplicate host runs once the required source gate is satisfied.

## Proven completion gate

1. Full host suite exits successfully on the exact final source/verifier candidate.
2. No required host regression is failed, omitted or silently skipped; any nonapplicable skip has explicit scoped justification.
3. No historical a8e92f05/c042026 result is transplanted onto later changed source.

## Outputs

1. final-source-host-results.json

## Evidence to submit

1. final-source-host-results.json
2. full-pytest-output.txt
3. host-skip-classification.json

## Source requirements

1. AGENTS.md — Verified workflows
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

1. source-host-verification

**Negative control:** Existing deliberate wrong-build, stale-state, unsafe-lifetime and gate-false-success controls pass by rejecting their intended invalid state.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
