# FSPT-208 — Prove sequence cancel and fresh-process resume without duplicates

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cancellation and resume must preserve exact committed-frame identity and bounded interaction. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-207](FSPT-207.md), [FSPT-005](FSPT-005.md), [FSPT-028](FSPT-028.md) |
| Advisory effort | 90–180 setup/review plus measured run time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/render.py
3. fluidSim_warp_blender51/blender/playback.py
4. PROPOSED:tests/acceptance/blender_fspt_sequence_acceptance.py
5. tests/cache_io/test_resume_rebake.py
6. tests/cache_io/test_committed_sequence.py

## Work steps

1. Start the same frozen sequence in an owned GUI process and request cancellation at a declared in-flight frame boundary.
2. Measure cancellation acknowledgment and controls usability separately from GPU/resource drain; retain exact completed/partial-frame status.
3. Resume through the established owner policy in a fresh process, validating source/cache/settings and already completed outputs before continuing.
4. Independently reopen all final outputs and compare the exact 240-frame manifest and image/source content to the uninterrupted control.
5. Verify public frame restoration and that only owned incomplete outputs are handled.

## Proven completion gate

1. Cancel acknowledgment <=250 ms and controls usable <=1000 ms; drain time is reported separately.
2. Resume yields exactly the same expected 240 completed source frames with no duplicates/skips and no stale-setting reuse.
3. Committed valid files remain unchanged; incomplete output never masquerades as completed.
4. No render-triggered solver stepping or unowned process/file cleanup occurs.

## Outputs

1. FSPT-208.cancel-resume-manifest.json
2. FSPT-208.interaction-and-drain-timing.json

## Evidence to submit

1. FSPT-208 original GUI cancel/resume recording with timestamps
2. FSPT-208 committed/partial/resumed file hashes and independent all-frame comparison
3. FSPT-208 fresh-process source/runtime identities and terminal/lease/cleanup receipts

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. export:owned-sequence-output
2. native:blender
3. native:gpu
4. native:owned-gui-window
5. native:windows-gpu

**Negative control:** Corrupt a completed frame, change cache/settings before resume or supply a partial file as complete; resume must refuse/revalidate correctly.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
