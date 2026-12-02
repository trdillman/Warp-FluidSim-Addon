# FSPT-206 — Prove exact-frame Final stills through the established render handoff

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A finished file must bind the requested authoritative state, not the newest available viewport image. |
| Phase / milestones | P5 / P5, M7 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-203](FSPT-203.md), [FSPT-172](FSPT-172.md), [FSPT-179](FSPT-179.md), [FSPT-123](FSPT-123.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–180 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_engine.py
2. fluidSim_warp_blender51/fspt/final_handoff.py
3. fluidSim_warp_blender51/blender/render.py
4. fluidSim_warp_blender51/blender/playback.py
5. tests/render/test_fspt_final_engine_transitions.py
6. PROPOSED:tests/acceptance/blender_fspt_export_acceptance.py

## Work steps

1. Exercise the public Final render path for exact live and validated-cache source states, including a stale/latest-but-wrong surface.
2. Record requested timeline, actual solved/cache frame/time, epoch, source/build/channel revisions, camera and final samples in file/evidence identity.
3. Run plain, DOF and motion-blur stills using the already qualified sample owners and full pass/alpha output.
4. Verify Final arbiter handoff, completion/failure and public frame restoration without renderer-triggered solver steps.

## Proven completion gate

1. Each successful file matches the exact requested authoritative frame/source and declared camera/effect settings.
2. A wrong source, wrong epoch, stale surface or incomplete shutter sample fails instead of exporting the latest viewport pixels.
3. No duplicate solver stepping and frame/state restoration follows the existing owner policy.
4. Existing Final resource-retirement and failure-hold tests remain passing.

## Outputs

1. FSPT-206.exact-frame-proof.json
2. FSPT-206.original-stills-and-source-manifest

## Evidence to submit

1. FSPT-206 exact requested/actual source tuples and output hashes
2. FSPT-206 public render/restoration/no-extra-step trace
3. FSPT-206 raw files, independent reader result and complete terminal/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §8 Frozen export contract
2. tests/render/fixtures/fspt_acceptance_contract_v1.json $.export
3. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 5
4. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#phased-implementation-milestones

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. owner:playback-cache-interface
5. writer:final-handoff

**Negative control:** Request frame N while offering only valid-looking N-1/N+1 geometry or a same-number different cache identity; Final must refuse the mismatch.

**If the gate fails:** Keep the export requirement OPEN and retain failed outputs only as labeled evidence, never completed delivery. Trace the deepest owner and sibling lane, repair the evidenced defect and repeat affected semantic/reader/native controls without changing pass meanings or source ownership.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
