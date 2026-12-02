# FSPT-317 — Independently freeze the measurement harness and runtime plan

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Clock authenticity, baseline semantics and native ownership require independent adjudication before final measurement. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-289](FSPT-289.md), [FSPT-297](FSPT-297.md), [FSPT-309](FSPT-309.md), [FSPT-310](FSPT-310.md), [FSPT-315](FSPT-315.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-018](FSPT-018.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md) |
| Advisory effort | [50, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Immutable adapter/verifier diff, exact runner commands from implementation and reviewed distribution/runtime provenance.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Review the real instrumentation path, matched-demand obligations, bounded resources and no hidden solver/resolution/quality changes.
2. Freeze exact commands and per-instance startup/execution/drain budgets using the existing normal admitted route and private profiles.
3. Check no new gateway/Vulkan dependency exists for established CUDA/evaluated measurement; require mode-specific evidence only for a selected new route.
4. Approve the immutable harness/fixtures/reference plan for native trials or identify a specific blocking defect.

## Proven completion gate

1. No unresolved measurement-authenticity, baseline, clock, resource or native-ownership defect remains.
2. Each trial/soak is admitted with sufficient separate budgets and one owned GPU/Blender lane at a time.
3. All immutable harness/reference/profile bindings predate candidate evaluation; no generic contract PASS is treated as native proof.

## Outputs

1. joint-harness-review.json
2. joint-native-command-manifest.json

## Evidence to submit

1. joint-harness-review.json
2. joint-native-command-manifest.json
3. approved-budget-table.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §5; §9
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Global constraints; Package 6
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Solver overhead benchmark

## Shared resource locks

1. independent-performance-review

**Negative control:** Offer a command with a 600-second total cap for a 600-second soak or a changed quality fingerprint; review refuses dispatch.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
