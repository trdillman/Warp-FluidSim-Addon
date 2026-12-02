# FSPT-645 — Verify an off-machine restorable source, package and evidence checkpoint

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OF — Open-weight, fast, high reasoning; calibrated narrow coding |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Calibrated narrow deterministic remote hash/restore work after the evidence manifest is sealed; an independent frontier reviewer assesses completeness. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-643](FSPT-643.md) |
| Advisory effort | [30, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Sealed source/verifier identity, canonical packages and original raw evidence; available already authorized remote backup route.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. docs/RELEASING.md

## Work steps

1. Create or identify an owned off-machine checkpoint containing source/commit identity, exact packages, evidence manifests and retained raw originals without adding proof bundles back to the active PR.
2. Independently query the remote provider or repository for committed/uploaded objects and full hashes; do not infer cloud completion from a local Dropbox-folder path.
3. Restore a representative complete package/evidence manifest and required source reference into a disposable location; verify hashes and reproduction/recovery instructions.
4. Record remote object IDs/locators, recovery scope and any unverified binary/raw component explicitly.

## Proven completion gate

1. Source and required binary/evidence artifacts have independently observed off-machine identities and matching full hashes.
2. A disposable restore verifies completeness and byte identity for the declared recovery set.
3. The older local Dropbox copy remains cloud-unconfirmed unless independently proven; local presence alone cannot pass.

## Outputs

1. remote-recovery-verification.json

## Evidence to submit

1. remote-recovery-verification.json
2. remote-object-hash-index.json
3. disposable-restore-check.json

## Source requirements

1. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7; removed active-PR proofs
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Evidence and release boundaries
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

1. owned-backup-checkpoint

**Negative control:** Change a remote manifest hash or omit the binary package from the restored set; recovery acceptance fails.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
