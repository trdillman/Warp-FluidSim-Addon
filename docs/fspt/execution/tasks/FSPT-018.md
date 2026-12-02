# FSPT-018 — Exercise repaired recorder finalization in real Blender

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-005](FSPT-005.md), [FSPT-006](FSPT-006.md), [FSPT-014](FSPT-014.md), [FSPT-010](FSPT-010.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_live_acceptance.py
2. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Start one admitted fixture and cross the 16-accepted-state trigger with the exact repaired recorder.
2. Run the existing bounded capture window and allow only its proven resource/receipt finalization reserve.
3. Preserve every original image, journal, worker terminal receipt and supervisor exit.

## Proven completion gate

1. Native recorder startup is actually reached and the separate worker terminal receipt is retained.
2. No capture occurs after the fixed cutoff; finalization stays within the absolute drain budget.
3. All original frame hashes, missed slots, owned resources and clean lease retirement are recorded.

## Outputs

1. recorder-native.json

## Evidence to submit

1. recorder-native.json
2. capture-journal.jsonl
3. worker-terminal.json
4. original-frames/
5. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** Use the already bound owned-child controls to show that a missing/late terminal proof remains a failed outcome.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
