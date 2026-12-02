# FSPT-002 — Bind the frozen requirements and existing accepted evidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Narrow deterministic evidence transformation; use a locally calibrated coding model. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. docs/fspt/P0_RECONCILIATION.md

## Work steps

1. Hash the exact contract and fixture and extract their required dimensions, tolerances, tiers and profiles.
2. Verify retained P0, P1, M1 and a8 host evidence locators and their declared scope; reuse unchanged proof.
3. Record which claims need new native or installed evidence and which inputs would invalidate reuse.

## Proven completion gate

1. All extracted values match the frozen JSON; no diagnostic resolution or 6-bounce setting replaces the production presets.
2. Source, package, native, optical and performance claims occupy distinct fields.
3. A stale or missing historical artifact is reported as unavailable rather than reconstructed as passing.

## Outputs

1. requirements-binding.json

## Evidence to submit

1. requirements-binding.json
2. historical-evidence-index.json
3. binding-validation.log

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Feed one mismatched contract digest into the binding check; it must be rejected.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
