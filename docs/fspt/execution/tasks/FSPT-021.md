# FSPT-021 — Validate temporal coverage and journal recovery

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Narrow deterministic evidence transformation; use a locally calibrated coding model. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-018](FSPT-018.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/fspt_visibility_trace.py
2. tests/render/test_fspt_visibility_trace.py
3. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Recover the native committed journal and independently verify batch/event counts and tail status.
2. Match each capture receipt to its original file, timestamp and owned window.
3. Compute observed coverage and missing intervals without interpolating unseen frames.

## Proven completion gate

1. Complete journals have no missing/uncommitted tail; interrupted ones are explicitly incomplete prefixes.
2. Every retained capture hash matches and every missed slot/gap is disclosed.
3. Observed-window evidence is not described as continuous display or physical scan-out when coverage cannot establish it.

## Outputs

1. coverage-report.json

## Evidence to submit

1. coverage-report.json
2. journal-recovery.json
3. original-hash-manifest.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** Truncate a copy of the journal and remove one copied capture; completeness must fail while originals remain intact.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
