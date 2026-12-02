# FSPT-209 — Reject failed sequence outputs and prove owned cleanup

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Write failures must not corrupt success receipts or discard the original rendering error. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-207](FSPT-207.md), [FSPT-208](FSPT-208.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/render.py
3. PROPOSED:tests/acceptance/blender_fspt_sequence_acceptance.py
4. tests/render/test_fspt_final_failure_holds.py
5. tests/render/test_fspt_report_writer.py

## Work steps

1. Inject bounded write/rename/readback failures into owned temporary sequence output, including Windows sharing semantics and an incomplete pass payload.
2. Require the original render/export error, requested frame and partial-output identity to survive reporting/cleanup failures.
3. Verify no completed receipt/file is published for the failed frame and resume cannot reuse it without validation.
4. Drain only proven owned work and preserve resources until reader/GPU completion; retain failed attempt evidence and restore public frame state.

## Proven completion gate

1. A failed output never receives COMPLETE status or counts toward 240; successful earlier files remain intact.
2. Original failure outcome is preserved even if cleanup/report writing also fails.
3. No foreign file/process is deleted or killed; uncertain resource ownership stays quarantined and reported.
4. Fresh independent reader/manifest validation rejects all injected malformed/incomplete artifacts.

## Outputs

1. FSPT-209.failure-injection-matrix.json
2. FSPT-209.owned-cleanup-receipt.json

## Evidence to submit

1. FSPT-209 original errors, partial files and immutable prior successful hashes
2. FSPT-209 independent-reader rejection and no-complete-status controls
3. FSPT-209 observed owned process/resource drain and terminal receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. export:owned-sequence-output
2. native:blender
3. native:gpu
4. native:windows-gpu

**Negative control:** Force report writing and cleanup to fail after a deliberate file-write error; the original failure and incomplete-frame status must remain observable.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
