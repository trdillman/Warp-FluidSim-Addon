# FSPT-204 — Roundtrip native 32-bit linear EXR and all named passes independently

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | File output is a separate product boundary that requires an independent codec/readback path. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-203](FSPT-203.md), [FSPT-192](FSPT-192.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-193 native channel mapping and independent reader/version
4. FSPT-203 complete passes and FSPT-192 evidence
5. Existing native runner/private profile/storage hooks

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. tests/acceptance/blender_fspt_acceptance.py
3. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py
4. PROPOSED:tests/render/test_fspt_pass_semantics.py

## Work steps

1. Use the existing admitted native Final route to write actual 32-bit scene-linear RGBA OpenEXR with every required named pass from the frozen mixed-material fixtures.
2. Record active color configuration, format/depth/channel mapping, source/frame identity and complete file hashes.
3. Reopen in a fresh independent versioned reader outside the renderer's writer path; inspect header/channel types and compare raw arrays.
4. Test HDR values >1, transparent/glass/cutout edges, no-hit Depth infinity and checkerboard/colored-background compositing.
5. Retain source/native and independent-reader terminal receipts separately.

## Proven completion gate

1. EXR stores 32-bit floating-point radiance and all ten named semantic passes with correct channels; no display transform is baked in.
2. Combined is premultiplied; Alpha/Depth/Normal/Albedo no-hit values and additive identity survive within the reviewed float encoding bound.
3. Scene-linear HDR is not clamped and independent compositing agrees with the reference.
4. Synthetic P0 buffers or only Blender reloading its own output do not satisfy this native independent-reader gate.

## Outputs

1. FSPT-204.exr-roundtrip-manifest.json
2. FSPT-204.independent-reader-comparison.json

## Evidence to submit

1. FSPT-204 original EXR32 files and channel/header hashes
2. FSPT-204 raw renderer arrays and independent reader arrays/composites
3. FSPT-204 native/writer and fresh reader commands, versions and terminal receipts

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. reader:independent-exr

**Negative control:** Write half-float EXR, bake sRGB/active display transform, omit a named pass or corrupt one channel; header/value/identity validation must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
