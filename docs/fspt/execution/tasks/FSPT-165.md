# FSPT-165 — Integrate next-event estimation, MIS and environment importance sampling

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Unbiased combination of BSDF/light strategies is a high-risk shared transport seam. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-140](FSPT-140.md), [FSPT-141](FSPT-141.md), [FSPT-151](FSPT-151.md), [FSPT-142](FSPT-142.md), [FSPT-163](FSPT-163.md), [FSPT-160](FSPT-160.md), [FSPT-155](FSPT-155.md) |
| Advisory effort | 120–240 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. fluidSim_warp_blender51/fspt/backend.py
3. tests/render/test_fspt_sampling.py
4. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Add independent estimator controls for diffuse/rough/glass paths, multiple light strategies, delta events and HDR directions.
2. Implement explicit light visibility and MIS weights with matching BSDF/light PDFs, including required transmission-path handling.
3. Build/update environment importance data from owned world records and retain a uniform-sampling control.
4. Check occlusion, shadow rays through required transparent/medium content, emitter-hit weighting and indirect lighting.
5. Compare means across independent seeds before any performance interpretation.

## Proven completion gate

1. Each strategy agrees in expected radiance with independent references; MIS does not double-count emitter/world hits.
2. Shadows and indirect light respond to actual geometry/material changes and required transmission paths remain reachable.
3. Scene-linear radiance remains finite/nonnegative and unclamped; any experimental sampling optimization preserves raw reference mode.

## Outputs

1. FSPT-165 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-165.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-165.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/backend.py
2. file:fluidSim_warp_blender51/fspt/kernels.py
3. file:tests/acceptance/blender_fspt_optical_acceptance.py
4. file:tests/render/test_fspt_sampling.py
5. writer:fspt-backend
6. writer:fspt-integrator

**Negative control:** Disable a PDF factor, count a delta path twice or treat refractive visibility as opaque; independent energy/path-class controls must reject each mutation.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
