# FSPT-426 — Run one complete normal production gate on the final source

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The release gate requires one genuine complete owned invocation and terminal manifest. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-424](FSPT-424.md), [FSPT-425](FSPT-425.md), [FSPT-422](FSPT-422.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md), [FSPT-018](FSPT-018.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Reviewed distribution, certified bundled Python, locked Warp wheel, immutable final source/verifier and complete coverage inventory.

## Files / inspected seams

1. tools/run_production_gate.py
2. tools/gate/qualification.py
3. tools/storage_hygiene/integration.py
4. tools/storage_hygiene/policy.json
5. docs/RELEASING.md
6. tools/performance_budget.py

## Work steps

1. Bind exact candidate/runtime/loaded paths and reviewed distribution; follow task-start storage ownership and reserve one admitted GPU/Blender lane with private profiles.
2. Run python tools/run_production_gate.py --include-gui --measure-budget through normal routing with all mandatory storage hooks enabled.
3. Retain the entire invocation, mandatory child results, failed attempts, raw performance data, original visuals and automatic start/end storage reports.
4. Require conclusive owned process/job/listener cleanup and clean sampled terminal lease; unknown foreign work stays unknown and contaminates the run.
5. Validate the actual full-pass manifest and terminal return code without stitching separate child markers or importing another run’s component pass.

## Proven completion gate

1. The exact full normal gate completes successfully with every mandatory native optics/export/sequence/joint/demo/solver/storage/GUI result present.
2. A contaminated/admission-blocked/timed-out/incomplete invocation cannot contribute a full or promoted component pass.
3. Owned terminal state is conclusively clean and all raw artifacts are identity-bound; hooks and frozen reference/threshold files remain unchanged.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. production_gate_manifest.json
2. full-production-terminal.json

## Evidence to submit

1. production_gate_manifest.json
2. full-production-console.txt
3. full-production-terminal.json
4. native-child-raw-index.json
5. storage-start-end-reports.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §9
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7
3. AGENTS.md — Active local development workflow; Verified workflows
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Concrete release-gate gap

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. production-gate-exclusive
4. windows-blender-owned-job

**Negative control:** The verifier’s omitted-child and contamination controls must already reject; any actual contaminated run is retained as failed rather than cleared or retried unchanged.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
