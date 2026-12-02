# FSPT-432 — Install the exact Windows package and attest loaded payload identity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An installed claim must prove actual loaded code and native libraries in a fresh private process. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-429](FSPT-429.md), [FSPT-005](FSPT-005.md), [FSPT-020](FSPT-020.md), [FSPT-028](FSPT-028.md) |
| Advisory effort | [35, 80] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen Windows package and reviewed runtime provenance; disposable private profile and owned process.

## Files / inspected seams

1. tools/release/install_local.py
2. tools/release/smoke_test_blender.py
3. tests/acceptance/blender_installer_preferences_acceptance.py
4. tests/gate/test_fspt_invocation_binding.py
5. fluidSim_warp_blender51/blender_manifest.toml

## Work steps

1. Create a fresh private profile/extensions directory and record its initial state; keep ordinary user profiles untouched.
2. Install the exact canonical package through the existing installer and start the supported owned Blender process.
3. Observe loaded add-on Python paths/hashes, native library/wheel paths/hashes, Blender/Python/Warp/backend/driver/GPU identifiers and selected/executed device.
4. Test wrong-build/missing-dependency/forbidden backend substitution refusal in isolated copies and retain installer/launch terminal records.

## Proven completion gate

1. Every loaded product/native payload matches the frozen package and supported runtime; no checkout/import-path shadowing or CPU/other-renderer substitution.
2. Fresh private-profile install and registration complete successfully without an on-user-machine development compiler.
3. Identity receipt names actual observed runtime/paths/device, not expected configuration values.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. windows-installed-identity.json

## Evidence to submit

1. windows-installed-identity.json
2. windows-install-console.txt
3. windows-loaded-payload-hashes.json
4. installed-identity-negative-controls.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §9
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C14; Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. private-installation
4. windows-blender-owned-job

**Negative control:** Place an alternate checkout/module on the test import path or remove a required native dependency; the installed verifier refuses the mismatched route.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
