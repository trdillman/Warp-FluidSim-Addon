# FSPT-289 — Freeze the complete workload/profile/route qualification matrix

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An immutable row inventory prevents a failing tier or profile from disappearing. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [35, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen contract fspt-p0-20261127-v1 and current supported baseline route; optional route decisions remain separate.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Compute the canonical JSON SHA-256 of the frozen contract and bind product/verifier/runtime/fixture identities.
2. Enumerate FIXED 250k/1M/4M triangle tiers, LIVE 100k/500k/1M particle tiers, validated-cache counterparts and the unmodified authored 24-Hz Dam Break primary.
3. Instantiate native1080p Live 1/2/4-spp profiles separately, plus Paused64 and Final1024 applicable quality/timing rows; enumerate fixed/orbit/cut and light/material-edit cases.
4. Attach one task-instance ID, claim scope, required dependencies and retained receipt slots to each row; no availability or performance result is assumed.

## Proven completion gate

1. All required workloads, tiers, profiles and scenario cases have unique explicit instance IDs and no omitted rows.
2. 1920×1080 internal/output, seed31, 12 total scattering events and history/clamp/adaptation/upscaling OFF remain immutable.
3. A row can be Not run, Blocked or Failed but cannot disappear or inherit a different row’s pass.

## Outputs

1. fspt-performance-matrix.json
2. fspt-performance-contract-hash.json

## Evidence to submit

1. fspt-performance-matrix.json
2. fspt-performance-contract-hash.json
3. matrix-review.md

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–5
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/profiles/protocol
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Performance contract

## Shared resource locks

1. file:tests/acceptance/blender_fspt_joint_performance.py
2. file:tools/gate/fspt_contract.py
3. file:tools/profiling/profile_fspt_joint.py
4. performance-fixture-writer

**Negative control:** Delete a required 4M/1M tier or 4-spp row in a copied matrix; completeness validation rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
