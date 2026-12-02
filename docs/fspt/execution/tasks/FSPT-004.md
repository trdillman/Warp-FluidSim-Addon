# FSPT-004 — Confirm durable key-rejection diagnostics at the new candidate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Narrow deterministic evidence transformation; use a locally calibrated coding model. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-002](FSPT-002.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/render/test_fspt_live_acceptance_contract.py
4. tests/render/test_fspt_async_live_contract.py
5. tests/render/test_fspt_report_writer.py

## Work steps

1. Inspect the published rejected-key recorder and focused receipts; identify relevant candidate deltas.
2. Bind or rerun the fixed-field, scene-only, write-failure and accepted-count controls for those deltas.
3. Record exact prior/candidate keys, named differences and immutable state/pixel provenance in one forced rejection.

## Proven completion gate

1. Camera/width/height/bounces/seed changes reject; scene-digest-only advancement remains valid.
2. Rejected observation persists before the original assertion and does not increase accepted counts.
3. Write/raw-output/cleanup errors preserve the original failure.

## Outputs

1. key-diagnostics-binding.json

## Evidence to submit

1. key-diagnostics-binding.json
2. forced-key-rejection.json
3. targeted-controls.log

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
