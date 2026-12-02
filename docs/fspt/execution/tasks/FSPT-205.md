# FSPT-205 — Roundtrip native 16-bit display PNG with straight alpha

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | PNG combines quantization, active color management and unpremultiplication, each requiring independent evidence. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-203](FSPT-203.md), [FSPT-192](FSPT-192.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-193 approved alpha/precision policy and independent reader/version
4. FSPT-203 full pass/alpha output; FSPT-192
5. Existing owned native runner/private profile/storage hooks

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. tests/acceptance/blender_fspt_acceptance.py
3. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py
4. PROPOSED:tests/render/test_fspt_pass_semantics.py

## Work steps

1. Render and save actual 16-bit display-referred RGBA PNG through the active certified Blender view transform exactly once.
2. Use the frozen Standard/None/sRGB configuration for numeric fixtures plus a recorded nondefault artist configuration for honored-output behavior.
3. Convert premultiplied radiance to straight alpha with an explicit zero-alpha policy from FSPT-193; test edge/HDR/exposure cases.
4. Reopen with a fresh independent PNG reader and compare integer samples against independently computed transformed/quantized expectations.
5. Composite on checkerboard and colored backgrounds and retain originals alongside EXR-derived reference composites.

## Proven completion gate

1. PNG header/sample data is 16-bit RGBA with straight alpha; no accidental 8-bit file.
2. The active view transform occurs exactly once; expected code values agree within declared 16-bit quantization/error bounds.
3. Zero-alpha conversion is finite and does not create edge fringes; glass coverage remains geometric.
4. Artist configuration is honored and recorded, while frozen numerical fixtures keep their fixed transform.

## Outputs

1. FSPT-205.png-roundtrip-manifest.json
2. FSPT-205.quantization-and-compositing.json

## Evidence to submit

1. FSPT-205 original PNG16 files and raw 16-bit reader data
2. FSPT-205 transform configuration/hash and independent expected code values
3. FSPT-205 checkerboard/colored composites and native/reader terminal receipts

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. reader:independent-png

**Negative control:** Apply the view transform twice, keep premultiplied PNG RGB, divide blindly by zero or emit 8-bit PNG; independent header/value/composite checks must fail.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
