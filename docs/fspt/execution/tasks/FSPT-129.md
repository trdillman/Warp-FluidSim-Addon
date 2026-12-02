# FSPT-129 — Extend existing optical evidence adapters for references, masks and uncertainty

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A strict reusable adapter is needed to prevent candidate-dependent masks or weak statistical claims. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. tools/gate/fspt_contract.py
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tests/render/test_fspt_acceptance_contract.py
4. tests/acceptance/blender_fspt_acceptance.py
5. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Inspect existing contract evaluation and reuse its numerical rules; add only missing fixture/reference evidence adapters inside the existing acceptance/gate structure.
2. Register the eight frozen optical fixture families and exact native-1080p profile IDs, independent seed groups and all required mask roles.
3. Require same-build Cycles 4096-spp start with doubling to 65536, converging-pair hashes and masks frozen before candidate measurement.
4. Implement validation of 99% confidence bounds, half-width <=one quarter tolerance, nonempty masks and independent analytic/reference provenance.
5. Add rejection controls before any candidate-quality evaluation.

## Proven completion gate

1. Convergence requires successive reference change below one quarter of applicable Final tolerance; unconverged references are BLOCKED.
2. NMAE uses luminance weights (0.2126,0.7152,0.0722), white 1 and fixed dark floor 0.01 before display transform.
3. Masks cannot be created/changed after candidate output; upper error estimate+uncertainty and lower coverage estimate-uncertainty are enforced.
4. No competing acceptance framework or alteration of frozen thresholds is introduced.

## Outputs

1. FSPT-129 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-129.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-129.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:tests/acceptance/blender_fspt_acceptance.py
2. file:tests/acceptance/blender_fspt_optical_acceptance.py
3. file:tests/render/test_fspt_acceptance_contract.py
4. file:tools/gate/fspt_contract.py
5. writer:appearance-fixtures
6. writer:fspt-gate-adapters

**Negative control:** Feed an empty/late-frozen mask, unconverged reference, point-only confidence estimate and candidate-scaled denominator; all must reject.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
