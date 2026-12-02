# FSPT-211 — Close source export integration with independent pass and sequence review

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Final export closure must account for every semantic pass, format, exact-frame and failure endpoint. |
| Phase / milestones | P5 / P5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-192](FSPT-192.md), [FSPT-204](FSPT-204.md), [FSPT-205](FSPT-205.md), [FSPT-206](FSPT-206.md), [FSPT-207](FSPT-207.md), [FSPT-208](FSPT-208.md), [FSPT-209](FSPT-209.md), [FSPT-210](FSPT-210.md), [FSPT-123](FSPT-123.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. All required FSPT-193..087 artifacts and FSPT-192 receipts on the final integrated candidate
4. Core/incident closure identities and release-owner installed repeat inventory

## Files / inspected seams

1. tests/render/fixtures/fspt_acceptance_contract_v1.json
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
3. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
4. tools/run_production_gate.py

## Work steps

1. Freeze the integrated source/verifier after all export changes and rebind any invalidated appearance receipts on that exact candidate.
2. Audit all ten pass meanings, additive identity, alpha/color/bit-depth semantics, both Final camera effects and exact-frame/240-frame/cancel-resume/failure/cache evidence.
3. Have an independent FD reviewer reproduce decisive semantic/reader checks from originals and inspect ownership/restoration findings.
4. Hand the immutable source export manifest and all required installed-repeat cases to the packaging/platform owner; do not label source results as installed.
5. Export the completion anchor only when every mandatory row is satisfied and no native/output failure is hidden.

## Proven completion gate

1. All ten named passes, EXR32 linear/premultiplied and PNG16 display/straight semantics have actual independent-reader evidence.
2. A complete fresh-process 240-frame run, cancel/fresh-resume and fault controls pass with exact source-frame mapping.
3. Required DOF/motion, cache/geometry exports and existing ownership remain qualified on the applicable integrated candidate.
4. Export FSPT-211 = FSPT-211; installed Windows/Linux/full-gate/performance/release acceptance remains the release workstream's separate requirement.

## Outputs

1. FSPT-211.export-integration-manifest.json
2. FSPT-211.independent-export-review.md
3. FSPT-211

## Evidence to submit

1. FSPT-211 ten-pass/format/sequence/cache requirement-to-receipt mapping
2. FSPT-211 independent semantic/readback review with original file hashes
3. FSPT-211 explicit source-versus-installed handoff and remaining platform gate list

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

None beyond the runbook.

**Negative control:** Substitute an opaque Combined-only still, synthetic pass buffers, a 239-frame sequence or source receipt labeled installed; closure audit must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
