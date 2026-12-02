# FSPT-193 — Freeze ten-pass records, reductions and Blender channel mapping

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Pass definitions span path classification, stochastic sample reduction and native export registration. |
| Phase / milestones | P5 / P5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-127](FSPT-127.md), [FSPT-164](FSPT-164.md), [FSPT-001](FSPT-001.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-125.pass-api-and-reader-capability.json: observed certified-runtime mapping; no native API is inferred from documentation alone

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. fluidSim_warp_blender51/blender/fspt_engine.py
4. tests/render/fixtures/fspt_acceptance_contract_v1.json
5. tests/render/test_fspt_engine_boundary.py
6. PROPOSED:tests/render/test_fspt_pass_semantics.py
7. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py

## Work steps

1. Map exactly Combined, Alpha, Depth, Normal, Albedo, Emission, Environment, Direct, Indirect and Transmission to immutable result records and observed supported Blender pass-registration/export channels.
2. Specify non-null event counting and the refraction/BTDF marker independently of total bounce bookkeeping.
3. Resolve previously unspecified per-pixel sample reduction for first-hit attributes and the primary-ray origin under AA/DOF/motion and any zero-alpha background representation with the contract owner; preserve the frozen first-hit/coverage/additive meanings.
4. Freeze a computed floating-point/encoding error policy from the actual reductions, without loosening optical thresholds or inventing arbitrary tolerances.
5. Add host semantic/registration completeness controls within the existing test/gate machinery and bind an independent reader capability/version for later native checks.

## Proven completion gate

1. Exactly ten required semantic passes are represented with declared channel counts/types/no-hit values and observation-backed native mapping.
2. Combined.rgb = Emission+Environment+Direct+Indirect before display transform; Transmission is overlapping diagnostic only.
3. No motion-vector pass is exposed; unresolved reduction/representation ambiguity blocks the dependent implementation until concrete review.
4. Pass buffers retain submitted source/image identity and owned lifetime.

## Outputs

1. FSPT-193.ten-pass-contract.json
2. FSPT-193.sample-reduction-and-precision-review.md
3. FSPT-193.native-channel-and-reader-capability.json

## Evidence to submit

1. FSPT-193.result.json: candidate, verifier, commands, terminal status and negative controls
2. FSPT-193.review.md: independent review and findings

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. contract:ten-pass-interface
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/acceptance/blender_fspt_export_acceptance.py
6. file:tests/render/test_fspt_engine_boundary.py
7. file:tests/render/test_fspt_pass_semantics.py
8. writer:fspt-contracts
9. writer:fspt-engine

**Negative control:** Omit one pass, add Transmission to the additive sum, claim an unobserved channel signature or leave stochastic reduction unspecified; completeness review must reject.

**If the gate fails:** Stop the affected pass work at a concrete reviewed ambiguity or missing native reader/API capability. Preserve all ten frozen meanings, do not guess current Blender signatures, and do not convert a missing capability into an exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
