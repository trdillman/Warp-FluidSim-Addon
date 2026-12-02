# FSPT-539 — At least50 real GUI lifecycle/arbitration/retirement cycles

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Each supported platform needs actual artist and performance evidence from its own installed runtime. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-123](FSPT-123.md), [FSPT-018](FSPT-018.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "case": "lifecycle_50"
}
```

## Inputs

1. Frozen Linux support/route matrix, native installed identity and exact source-equivalent fixtures/references/profiles.
2. The Linux functional ≥600-second soak binds the same exact installed authored-profile performance-soak receipt from FSPT-567 only if all functional assertions, visual coverage, quality and candidate inputs match; otherwise materialize a separate explicitly justified native instance.
3. Execute only this named instance: {"case": "lifecycle_50", "platform": "linux_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/acceptance/blender_fspt_async_viewport_acceptance.py
4. tools/gate/fspt_evidence.py
5. tools/gate/fspt_contract.py
6. PROPOSED: tools/profiling/profile_fspt_joint.py
7. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
8. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
9. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Verify exact installed Linux package and native GUI lifecycle case inventory.
2. Run≥50 real GUI lifecycle cycles covering reset/undo/delete/scene changes/resize/device-renderer switches/save-reopen and play/pause/refine/resume.
3. Exercise delayed readers/graphics fences, full slots, multi-view arbitration, cancel and Final handoff; inspect idle/RNA/subscription retirement.
4. Retain original recordings, allocation/event receipts and conclusive owned cleanup.

## Proven completion gate

1. At least50 required real GUI cycles complete without stale output, crash, deadlock or ownership leak.
2. Two total geometry slots include retired generations; every reader/graphics fence lifetime and device-wide trace arbitration remains enforced.
3. No recurring FSPT capture/trace/polling survives the last consumer and no unrelated profile/process is modified.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: At least50 real GUI lifecycle/arbitration/retirement cycles.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. linux-lifecycle-50.json
2. linux-lifecycle-events.json
3. linux-lifecycle-originals.json
4. linux-lifecycle-terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

1. linux-blender-owned-job
2. native-gpu-exclusive
3. native:gpu
4. private-installation

**Negative control:** Delay graphics/trace completion while a view is deleted or Final starts; obsolete results cannot reappear and storage remains retained until safe.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
