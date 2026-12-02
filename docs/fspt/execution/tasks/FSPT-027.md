# FSPT-027 — Measure audit and recorder cost with a controlled comparison

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-005](FSPT-005.md), [FSPT-006](FSPT-006.md), [FSPT-018](FSPT-018.md), [FSPT-024](FSPT-024.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. docs/fspt/AUDIT_WORKER_EXPERIMENT.md
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/acceptance/fspt_visibility_trace.py
4. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201

## Work steps

1. Freeze a matched comparison using the supported audit modes and identical product/fixture settings.
2. Run bounded serialized trials measuring capture, audit, collection, upload and draw occupancy separately.
3. Retain original frames and whole intervals; label every observation-mode change.

## Proven completion gate

1. The comparison isolates its declared observer/audit factor and records any remaining confounders.
2. Measured gaps and observer work are retained for both modes with the same age guard.
3. No diagnostic mode is silently promoted to production acceptance or assumed to prove a cause.

## Outputs

1. audit-comparison-manifest.json

## Evidence to submit

1. audit-comparison-manifest.json
2. trial-a.json
3. trial-b.json
4. temporal-originals/
5. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** A run with changed scene/trace/observer settings outside the declared factor must be rejected as an unmatched comparison.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
