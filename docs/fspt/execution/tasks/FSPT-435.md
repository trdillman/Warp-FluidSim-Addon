# FSPT-435 — Run the Windows installed 50-cycle lifecycle and arbitration gate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Lifecycle stress crosses RNA, source, device, graphics and Final ownership. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-432](FSPT-432.md), [FSPT-123](FSPT-123.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md) |
| Advisory effort | [50, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact installed package and frozen native lifecycle case inventory from the integrated core.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_viewport_acceptance.py
2. tests/acceptance/blender_fspt_viewport_backend_acceptance.py
3. tests/render/test_fspt_final_handoff_lifetime.py
4. tests/render/test_fspt_idle_view_lifecycle.py
5. tools/gate/fspt_evidence.py

## Work steps

1. Execute at least 50 real GUI lifecycle cycles covering play/pause/refine/resume, reset, undo/redo, delete/replace, scene/domain changes and save/reopen.
2. Include actual viewport resize, renderer/device switch, multi-view fairness, cancel, device-wide arbitration and viewport-to-worker-Final handoff.
3. Observe delayed readers/graphics fences, full two-slot saturation, route changes and idle/RNA/subscription retirement on the actual backend.
4. Join original temporal captures, allocation/event receipts and terminal process/profile cleanup to the exact package.

## Proven completion gate

1. All required lifecycle cases and at least 50 cycles complete without stale presentation, crash, deadlock or leaked ownership.
2. Two total geometry slots including retired generations and every-reader/graphics fence lifetime remain enforced.
3. No consumer leaves recurring FSPT capture/tracing/polling; Final/render cancellation preserves owned resources until safe retirement.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. windows-installed-50-cycle.json

## Evidence to submit

1. windows-installed-50-cycle.json
2. installed-lifecycle-event-allocation-trace.json
3. installed-lifecycle-originals.json
4. installed-lifecycle-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C8/C9/C11/C12/C13
2. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507 — GPU lifetime and responsive presentation
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4; §9

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. private-installation
4. windows-blender-owned-job

**Negative control:** Delay graphics/trace completion while deleting a view or invoking Final; resources remain owned and obsolete results never reappear.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
