# FSPT-003 — Recover the supported commands and execution budgets

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-002](FSPT-002.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tools/run_production_gate.py
2. docs/RELEASING.md
3. tools/gate/launch_profile_safe_addon_review.py
4. tests/acceptance/blender_fspt_live_acceptance.py
5. tests/acceptance/blender_fspt_async_live_acceptance.py

## Work steps

1. Read actual CLI parsers and retained controller arguments; separate host, source-native and installed-native commands.
2. Record the private-profile, environment, queue/startup/execution/drain and storage prerequisites for each lane.
3. Check help or parsing without starting a GPU job; save exact replayable command arrays.

## Proven completion gate

1. Every command references an existing entry point and supported flag; working directory and interpreter are explicit.
2. A 600-second soak has additional startup/drain reservation; no task bypasses normal admission.
3. Document-only task work does not trigger the whole production gate.

## Outputs

1. runner-registry.json

## Evidence to submit

1. runner-registry.json
2. runner-help.txt
3. budget-map.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** An intentionally unsupported flag must fail parsing before any native process starts.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
