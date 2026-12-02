# FSPT-207 — Export and independently reopen a complete fresh-process 240-frame sequence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A complete sequence needs exhaustive source-frame and file evidence, not a short smoke or sample of frames. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-204](FSPT-204.md), [FSPT-205](FSPT-205.md), [FSPT-206](FSPT-206.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 setup/review; reserve actual measured full 240-frame execution |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-204 and FSPT-205 independent readers and FSPT-206 exact-frame proof
4. Frozen 240-frame expected range/name/source manifest and premeasured run budget

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/blender/render.py
3. fluidSim_warp_blender51/blender/playback.py
4. PROPOSED:tests/acceptance/blender_fspt_sequence_acceptance.py
5. tests/acceptance/blender_cache_export_pipeline.py

## Work steps

1. Freeze one 240-frame requested range, deterministic names, scene/cache identity, complete output format/pass/profile settings and expected source-frame manifest before running.
2. Launch a fresh certified private Blender process through the existing admitted runner with a measured adequate startup/execution/drain budget; export all 240 actual requested states.
3. Record every requested/actual source tuple, file completion and content fingerprint, including geometry/attribute/material time changes.
4. Reopen every file in a separate fresh independent reader process and verify channel/header/value/source/frame mapping; audit expected changing content against independent source evidence.
5. Retain all 240 output hashes, terminal status and raw originals; do not count partial outputs or loops as a complete sequence.

## Proven completion gate

1. Exactly 240 completed outputs have the frozen expected names/count/range, one-to-one correct source-frame identities and no skips/duplicates/recycled images.
2. All files independently reopen with required EXR32/PNG16/alpha/pass semantics for the declared output route.
3. Renderer callbacks never step the solver; stepping/restoration remains with established playback/export ownership.
4. The manifest has an actual successful fresh-process terminal receipt, not stitched partial run markers.

## Outputs

1. FSPT-207.sequence-240-manifest.json
2. FSPT-207.independent-all-frame-reader.json
3. FSPT-207.native-terminal.json

## Evidence to submit

1. FSPT-207 all 240 original output files and SHA256 list
2. FSPT-207 every requested/actual source/frame/sample tuple and content audit
3. FSPT-207 independent reader all-file report, command, runtime and terminal/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. export:owned-sequence-output
2. native:blender
3. native:gpu
4. native:windows-gpu

**Negative control:** Remove a frame, duplicate a prior frame under a new name or relabel a stale source tuple; exhaustive independent sequence validation must reject.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
