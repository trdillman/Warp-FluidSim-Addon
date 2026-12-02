# FSPT-007 — Bind the external controller and recorder sources

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Narrow deterministic evidence transformation; use a locally calibrated coding model. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-006](FSPT-006.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Locate the final e7ad33aa capture helper, its tests, controller, manifest and deployed broker pins from retained originals.
2. Hash current files and compare with the saved 321/36-test receipts; mark any changed component for relevant revalidation.
3. Record source owners and exact launch route without reading or publishing credentials.

## Proven completion gate

1. Helper, controller, tests and deployment identities have exact paths and hashes.
2. Overlapping test counts remain separate and no host result is promoted to native capture acceptance.
3. A changed deployment pin blocks the corresponding native lane rather than being silently accepted.

## Outputs

1. external-tool-binding.json

## Evidence to submit

1. external-tool-binding.json
2. pin-comparison.json
3. tool-owner-map.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** One copied mismatched descriptor/source pin must be refused before launching a process.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
