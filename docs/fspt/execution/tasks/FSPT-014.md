# FSPT-014 — Retain run-linked crash artifacts before cleanup

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Implementation spans source/runtime seams and needs strong integration judgment. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_HOST |
| Required baseline | True |
| Dependencies | [FSPT-012](FSPT-012.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Add bounded collection of crash paths, timestamps and relevant process-bound diagnostics before profile retirement.
2. Keep Live and uninstall outputs in different phase directories and preserve absent-artifact states.
3. Test prior-run, foreign-PID, truncated and missing crash files without inventing a stack.

## Proven completion gate

1. Only artifacts matched to the current owned phase are attached to its failure record.
2. A collector failure does not replace the original native failure or alter cleanup ownership.
3. Crash collection is bounded and contains no credential-bearing broker descriptor.

## Outputs

1. crash-collection-controls.json

## Evidence to submit

1. crash-collection-controls.json
2. crash-collector-tests.log
3. collector-diff.patch

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. external:discovered-controller-or-gateway
2. native:windows-owned-process

**Negative control:** A plausible old crash file with the wrong process/time must not be attached as current evidence.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `process`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
