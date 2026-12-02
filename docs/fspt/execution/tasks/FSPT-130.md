# FSPT-130 — Freeze motion-blur sample ownership through existing playback/cache owners

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Topology-changing shutter samples require an explicit attainable ownership policy before renderer changes. |
| Phase / milestones | P4 / P4, P5 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | [FSPT-126](FSPT-126.md), [FSPT-123](FSPT-123.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/render.py
2. fluidSim_warp_blender51/blender/playback.py
3. fluidSim_warp_blender51/blender/cache_bake.py
4. fluidSim_warp_blender51/fspt/final_handoff.py
5. fluidSim_warp_blender51/fspt/contracts.py
6. tests/render/test_fspt_final_handoff.py

## Work steps

1. Trace actual render/playback/cache time and geometry capabilities in the bound source; identify what exact shutter samples are already available and what owner extension is required.
2. Define a finite owned sample request/result and lifetime contract for 24 Hz centered 0.5-frame shutter offsets -0.25..+0.25 without inventing existing signatures.
3. Specify topology births/deaths, static/camera transforms, exact frame identity, two-slot bounded consumption, failure/refusal and restoration.
4. Obtain the existing playback/cache/core owners' concrete interface review; if a workflow/policy change is necessary, present that exact design for Tyler's decision before committing it.

## Proven completion gate

1. No render callback steps/resets/rebakes the solver; the existing state/cache owner alone supplies exact samples.
2. Naive index interpolation across remeshing is explicitly impossible under the contract.
3. The design is feasible within two total geometry slots including retired readers or is honestly BLOCKED with a concrete owner decision; no hidden scope reduction.

## Outputs

1. FSPT-130.motion-sample-contract.md
2. FSPT-130.capability-and-owner-decision.json

## Evidence to submit

1. FSPT-130.result.json: candidate, verifier, commands, terminal outcomes and controls
2. FSPT-130.review.md: independent review and finding disposition

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. contract:motion-sample-ownership
2. file:fluidSim_warp_blender51/blender/cache_bake.py
3. file:fluidSim_warp_blender51/blender/playback.py
4. file:fluidSim_warp_blender51/blender/render.py
5. file:fluidSim_warp_blender51/fspt/contracts.py
6. file:fluidSim_warp_blender51/fspt/final_handoff.py
7. file:tests/render/test_fspt_final_handoff.py
8. owner:playback-cache-interface

**Negative control:** Propose a sample record with only vertex indices at two remeshed times or an unowned live pointer; the interface review must reject it.

**If the gate fails:** Stop at the concrete unresolved capability/policy decision if exact owned samples are unavailable. Preserve motion blur as a required open endpoint; do not invent a solver-stepping renderer API or silently replace it with index interpolation.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
