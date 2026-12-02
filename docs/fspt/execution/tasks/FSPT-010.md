# FSPT-010 — Confirm the recorder repair inputs remain unchanged

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Narrow deterministic evidence transformation; use a locally calibrated coding model. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-007](FSPT-007.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Compare the repaired e7 helper and test hashes with the final host receipts.
2. Reuse unchanged 321 integration and 36 runtime checks; rerun only checks invalidated by actual source/runtime changes.
3. Freeze the capture window, finalization deadline, raw pixel format and coverage accounting for the native trial.

## Proven completion gate

1. The exact repaired helper is identified and its unchanged or revalidated host scope is explicit.
2. A terminal proof cannot authorize a late grab or reset the absolute drain deadline.
3. The 5 Hz requested schedule is not labeled achieved without measured coverage.

## Outputs

1. recorder-input-binding.json

## Evidence to submit

1. recorder-input-binding.json
2. recorder-host-receipt-links.json
3. capture-contract.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Reference the retained late-grab, missing-proof and slow-proof negative controls; rerun only if their inputs changed.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
