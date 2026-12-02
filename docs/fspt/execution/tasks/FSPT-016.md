# FSPT-016 — Re-run one bounded Live exit diagnostic

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-005](FSPT-005.md), [FSPT-006](FSPT-006.md), [FSPT-014](FSPT-014.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Freeze the historical package and 525x298, 1-sample, 6-bounce, seed-31 diagnostic fixture.
2. Run once with direct child exit and phase-specific artifact capture, using a declared deadline and clean admission.
3. Retain success, failure or non-reproduction with exact counts and complete cleanup.

## Proven completion gate

1. The attempt yields directly attributable native/launcher statuses or an explicit bounded observation gap.
2. All original artifacts and the first missing/failed step are retained; no blanket crash-cause assertion is made.
3. Non-reproduction is accepted only as diagnostic evidence; the unresolved incident remains open.

## Outputs

1. live-exit-diagnostic.json

## Evidence to submit

1. live-exit-diagnostic.json
2. live.stdout.log
3. live.stderr.log
4. native-exit.json
5. journal.jsonl
6. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** The earlier inert-child exit disagreement controls remain bound to the unchanged controller used here.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
