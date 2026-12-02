# FSPT-535 — Verify Windows install lifecycle and conclusive uninstall success

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | File absence cannot substitute for a successful installer process and clean ownership. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-433](FSPT-433.md), [FSPT-434](FSPT-434.md), [FSPT-435](FSPT-435.md), [FSPT-533](FSPT-533.md), [FSPT-534](FSPT-534.md), [FSPT-020](FSPT-020.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact Windows package and supported upgrade starting versions from FSPT-423; disposable private profiles/data.

## Files / inspected seams

1. tools/release/install_local.py
2. tests/acceptance/blender_installer_preferences_acceptance.py
3. tests/acceptance/run_installer_preferences_matrix.py
4. tests/acceptance/_installer_preferences_scenarios.py
5. docs/RELEASING.md

## Work steps

1. Run the documented supported fresh install, upgrade, disable/re-enable and uninstall scenarios using private copies and the canonical installer.
2. Record command exit codes, actual loaded/removed product resources, ownership, preferences and protected FluidSim data before/after.
3. Investigate any native installer crash through the resolved uninstall mechanism rather than treating absent directories as success.
4. Verify process/job/listener/lease retirement and reinstallation from the same package, with no damage to unrelated profiles/data.

## Proven completion gate

1. Each required installation lifecycle case exits successfully and matches expected resource ownership state.
2. Uninstall has a successful terminal process result and conclusive resource cleanup; an access violation cannot pass because files disappeared.
3. Existing user simulation/cache data and unrelated Blender profile state remain intact.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. windows-install-lifecycle-final.json

## Evidence to submit

1. windows-install-lifecycle-final.json
2. installer-process-exit-records.json
3. profile-data-before-after.json
4. windows-final-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C14; Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — 2 December checkpoint uninstall failure

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. private-installation
4. windows-blender-owned-job

**Negative control:** Inject a failed uninstall process after private file removal in the isolated verifier control; final uninstall acceptance remains failed.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
