# FSPT-012 — Retain the actual native child exit status

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Implementation spans source/runtime seams and needs strong integration judgment. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_HOST |
| Required baseline | True |
| Dependencies | [FSPT-007](FSPT-007.md), [FSPT-009](FSPT-009.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Extend only the owned native controller seam to hold the actual native process identity/handle through termination.
2. Record native exit separately from wrapper/bootstrap exit, including unavailable-handle outcomes.
3. Exercise real inert children with zero, nonzero and wrapper/native disagreement cases.

## Proven completion gate

1. Exit records bind executable, PID, creation time and held process; PID reuse cannot relabel another process.
2. A nonzero native exit cannot become successful because its wrapper returned zero.
3. Unknown native exit stays unknown and the original launcher status remains preserved.

## Outputs

1. native-exit-controls.json

## Evidence to submit

1. native-exit-controls.json
2. native-exit-tests.log
3. controller-diff.patch

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. external:discovered-controller-or-gateway
2. native:windows-owned-process

**Negative control:** Use a known nonzero owned inert child beneath a zero-exit wrapper; recorded native failure must survive.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `process`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
