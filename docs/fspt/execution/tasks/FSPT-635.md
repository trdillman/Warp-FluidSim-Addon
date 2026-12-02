# FSPT-635 — Native Linux Fresh-process 240-frame sequence with exact source-frame mapping, cancel/resume and failed-output refusal

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cross-platform native output and removal must be observed rather than inferred from package parity. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "case": "sequence_240_resume"
}
```

## Inputs

1. Qualified appearance/export runners and independent Linux readers; exact native installed package.
2. Execute only this named instance: {"case": "sequence_240_resume", "platform": "linux_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. tools/release/install_local.py
2. tests/acceptance/blender_fspt_acceptance.py
3. tests/acceptance/blender_cache_export_pipeline.py
4. tests/acceptance/blender_cache_vdb_export_acceptance.py
5. tests/acceptance/blender_alembic_export_acceptance.py
6. tests/acceptance/blender_usd_export_acceptance.py
7. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
8. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Start a fresh installed process and bind exact owned240-frame source/cache mapping, output naming/range, enabled passes and color settings.
2. Render the complete240-frame sequence through the public established state/export workflow without renderer-owned solver advancement.
3. Interrupt at the frozen control point, resume through the existing policy and verify already committed and newly produced source-frame identities.
4. Independently reopen the final outputs; check names/count/range, enabled pass validity, duplicates/skips and partial/failed-output refusal.
5. Retain the interrupted/resumed manifests, exact source/frame/epoch/state data, outputs and conclusive terminal cleanup.

## Proven completion gate

1. Exactly240 required source frames have the expected names/range and independently readable actual output with declared passes/settings.
2. No duplicate/skipped/incorrect source frame or replayed image supplies a sequence result; cancel/resume preserves committed mapping.
3. Failed or partial required output cannot be accepted as completed; unsupported required content fails unless an artist-selected documented approximation was already approved.
4. Renderer-triggered solver step count is zero and owned frame/state/resource restoration is correct.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Native Linux Fresh-process 240-frame sequence with exact source-frame mapping, cancel/resume and failed-output refusal.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-639_sequence_240_resume/sequence-240-native-result.json
2. FSPT-639_sequence_240_resume/240-frame-output-manifest.json
3. FSPT-639_sequence_240_resume/cancel-resume-journal.json
4. FSPT-639_sequence_240_resume/independent-sequence-reader.json
5. FSPT-639_sequence_240_resume/source-state-restoration.json
6. FSPT-639_sequence_240_resume/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6–9
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance

## Shared resource locks

1. linux-blender-owned-job
2. native-gpu-exclusive
3. native:gpu
4. owned-export-output
5. private-installation

**Negative control:** Copy one output under another source-frame name, remove a frame and inject partial output before resume in separate controls; all are rejected for exact mapping/commit reasons.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
