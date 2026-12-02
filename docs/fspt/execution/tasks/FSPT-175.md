# FSPT-175 — Preserve thin interfaces under translated coordinates and ray offsets

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Intersection offset errors can erase fluid sheets or cross media even when most images look correct. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-132](FSPT-132.md), [FSPT-156](FSPT-156.md), [FSPT-166](FSPT-166.md), [FSPT-170](FSPT-170.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. tests/render/test_fspt_sampling.py
3. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
4. tests/acceptance/blender_fspt_edge_acceptance.py

## Work steps

1. Construct close-interface, thin-sheet, grazing-hit and translated/reflected meter-scale fixtures with known boundaries.
2. Measure the current offset behavior before changing it; retain the existing P1 edge controls.
3. Implement the smallest robust offset/intersection correction consistent with evaluated geometry and medium side.
4. Verify both self-intersection avoidance and preservation of adjacent valid interfaces, including translated thin liquid.

## Proven completion gate

1. Qualified features at least 2 pixels wide and contrast >=0.02 remain available to the later >=0.95 precision/recall gate.
2. No skipped exit/entry, invented TIR transmission or nonfinite radiance is introduced.
3. Position/normal correspondence remains <=1e-6 m absolute and <=0.1 degrees on the frozen meter-scale fixtures.

## Outputs

1. FSPT-175 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-175.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-175.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/kernels.py
2. file:tests/acceptance/blender_fspt_edge_acceptance.py
3. file:tests/acceptance/blender_fspt_optical_acceptance.py
4. file:tests/render/test_fspt_sampling.py
5. writer:fspt-integrator

**Negative control:** Increase offset until it jumps a thin slab or remove it to trigger self-hits; independent interface/coverage controls must reject both.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
