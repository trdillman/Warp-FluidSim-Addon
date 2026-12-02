# FSPT-033 — Capture a short correctly visible changing-fluid workflow

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | VR — Vision-capable frontier, medium/large, high reasoning |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Original visual evidence must be inspected alongside its numeric provenance. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-032](FSPT-032.md), [FSPT-018](FSPT-018.md), [FSPT-005](FSPT-005.md), [FSPT-006](FSPT-006.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_live_acceptance.py
2. tests/acceptance/blender_fspt_live_acceptance.py
3. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Run a bounded existing dam-break workflow with play, pause/refine and resume under the repaired source.
2. Retain original temporal window evidence and matching state-linked raw frames.
3. Review every observed WAITING/blank interval and report uncovered intervals explicitly.

## Proven completion gate

1. Changing fluid is actually visible through the claimed observed interval and paused refinement/resume behave correctly.
2. State identity and both age clocks agree with displayed output; stale or wrong-state output is rejected.
3. The report declares measured coverage/gaps and claims only this bounded diagnostic, not realtime or continuous coverage beyond observation.

## Outputs

1. visible-workflow-review.md

## Evidence to submit

1. visible-workflow-review.md
2. visible-workflow.json
3. original-window-sequence/
4. raw-frames/
5. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
