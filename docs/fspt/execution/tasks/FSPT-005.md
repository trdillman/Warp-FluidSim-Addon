# FSPT-005 — Re-observe the actual supported Blender and GPU runtime

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Bounded change or existing-runner exercise with explicit controls. |
| Phase / milestones | P3 / M5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-003](FSPT-003.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_preflight.py
2. tests/acceptance/blender_fspt_p0_runtime_acceptance.py
3. tools/run_production_gate.py

## Work steps

1. Use the existing admitted bounded preflight with a private profile and exact candidate.
2. Record loaded Blender/Python/Warp/native paths, driver, executed GPU, graphics backend and package identities.
3. Retain process incarnation, lease/sampling and full cleanup receipts.

## Proven completion gate

1. Actual loaded environment matches the nominated supported runtime; mismatches block that lane.
2. An executed GPU operation and loaded-source identities are evidenced, not just device availability.
3. Owned jobs/profile and lease retire cleanly; no foreign process is modified.

## Outputs

1. runtime-manifest.json

## Evidence to submit

1. runtime-manifest.json
2. loaded-source.json
3. preflight.log
4. lease-terminal.json
5. cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. native:gpu

**Negative control:** Use the existing wrong-device or wrong-loaded-build control in a disposable profile; it must refuse qualification.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
