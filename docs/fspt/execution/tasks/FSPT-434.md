# FSPT-434 — Run the Windows installed 240-changing-state functional gate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Expanded functional progress requires new states and durable verifier evidence on the exact package. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-432](FSPT-432.md), [FSPT-031](FSPT-031.md), [FSPT-018](FSPT-018.md), [FSPT-033](FSPT-033.md) |
| Advisory effort | [45, 110] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact installed candidate and integrated shared verifier; declared functional fixture/settings and audit mode.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_live_acceptance.py
2. tests/acceptance/blender_fspt_live_acceptance.py
3. tests/acceptance/fspt_visibility_trace.py
4. tools/gate/fspt_evidence.py

## Work steps

1. Bind package/verifier/fixture and explicit audit mode with sufficient admitted startup/execution/drain budgets.
2. Run at least 240 newly solved, independently changing image states through actual installed Live playback.
3. Retain full prior/rejected keys and named differences if any fixed-key/epoch/progress assertion fails, including durable recorder fallback.
4. Correlate temporal screen captures with accepted images and CURRENT/RETAINED/WAITING/ERROR intervals, then collect conclusive terminal cleanup.

## Proven completion gate

1. At least 240 correct distinct state/image progress records pass the unchanged assertions on the exact package.
2. Durable keys/state/raw output survive any verifier/report/cleanup failure; an unrecorded mismatch cannot be reclassified as success.
3. Observed visible eligibility and output agree throughout the claimed interval; uncovered intervals and WAITING gaps are reported.
4. This functional result does not replace the ≥600-state paired performance protocol.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. windows-installed-240-state.json

## Evidence to submit

1. windows-installed-240-state.json
2. installed-live-key-journal.json
3. installed-live-original-recording.json
4. installed-240-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C5/C6/C12; FSPT-KEY-001
2. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507 — Expanded live
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §5; §9

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. private-installation
4. windows-blender-owned-job

**Negative control:** Run the established deliberate fixed-key/stale-state verifier injection on an isolated control before the genuine run; the failure is persisted and accepted counts do not advance.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
