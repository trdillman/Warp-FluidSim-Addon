# FSPT-638 — Documented Linux installation lifecycle after all owned runtime/export work ends

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cross-platform native output and removal must be observed rather than inferred from package parity. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-637](FSPT-637.md), [FSPT-633](FSPT-633.md), [FSPT-634](FSPT-634.md), [FSPT-635](FSPT-635.md), [FSPT-636](FSPT-636.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "case": "install_upgrade_disable_uninstall"
}
```

## Inputs

1. Qualified appearance/export runners and independent Linux readers; exact native installed package.
2. Execute only this named instance: {"case": "install_upgrade_disable_uninstall", "platform": "linux_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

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

1. Wait for all dependent Linux native/runtime/export work to finish and verify exact owned process/profile identity.
2. Run documented supported upgrade, disable/re-enable and canonical uninstall against private copies, retaining exact exit codes and before/after protected data hashes.
3. Verify the product’s owned resources/processes/listeners/lease retire conclusively and unrelated profiles/data remain unchanged.
4. Reinstall the same frozen package when required by the supported lifecycle case and retain its independent receipt.

## Proven completion gate

1. Every required Linux install lifecycle operation exits successfully and produces its expected ownership state.
2. Uninstall success requires conclusive process exit and owned-resource cleanup; missing files after a crash do not pass.
3. Protected FluidSim data and unrelated profiles remain unchanged; no development compiler is required for normal installed use.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Documented Linux installation lifecycle after all owned runtime/export work ends.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. linux-install-lifecycle.json
2. installer-exit-codes.json
3. protected-data-before-after.json
4. linux-owned-final-cleanup.json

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

**Negative control:** Inject failed uninstall after deleting only private test files; the missing files cannot override the failed process result.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
