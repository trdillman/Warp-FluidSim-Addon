# FSPT-536 — Observe and qualify the supported native Linux installed runtime

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Archive inspection and Windows ABI success cannot establish native Linux support. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-430](FSPT-430.md), [FSPT-423](FSPT-423.md), [FSPT-028](FSPT-028.md), [FSPT-020](FSPT-020.md) |
| Advisory effort | [50, 120] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Actual available supported Linux NVIDIA host and certified platform distribution/runtime pins; if unavailable the row remains Blocked/Not run.

## Files / inspected seams

1. tools/release/install_local.py
2. tools/release/smoke_test_blender.py
3. tools/release/wheels.lock.json
4. fluidSim_warp_blender51/blender_manifest.toml
5. docs/RELEASING.md

## Work steps

1. Read the supported Linux matrix and observe the actual host, driver, GPU UUID, graphics backend, Blender/Python/Warp and native ABI/dependency availability.
2. Install the exact Linux artifact in a fresh private profile/process and verify every loaded Python/native payload against the package.
3. Execute the required actual CUDA/graphics/API and missing/wrong-dependency negative controls without CPU/other-renderer substitution.
4. Bind private profile/process ownership and cleanup; preserve explicit missing-host/runtime blockers instead of reducing supported scope.

## Proven completion gate

1. The supported native Linux runtime and exact installed payload are observed and execute the claimed backend.
2. No Windows receipt, archive-only inspection, display name inference or unqualified runtime upgrade supplies a Linux result.
3. All runtime/dependency/backend negative controls reject for intended reasons with owned cleanup.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. linux-native-installed-identity.json

## Evidence to submit

1. linux-native-installed-identity.json
2. linux-loaded-payload-hashes.json
3. linux-runtime-native-controls.json
4. linux-runtime-terminal.json

## Source requirements

1. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Full product and release

## Shared resource locks

1. linux-blender-owned-job
2. native-gpu-exclusive
3. native:gpu
4. private-installation

**Negative control:** Load a wrong/missing native wheel or force a forbidden CPU/backend substitution in a private control; Linux qualification refuses it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
