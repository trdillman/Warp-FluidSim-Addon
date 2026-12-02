# FSPT-143 — Sample owned image textures with declared interpolation and extension

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Images introduce storage lifetime, dimensions and sampler semantics beyond graph translation. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-137](FSPT-137.md) |
| Advisory effort | 75–150 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/backend.py
4. fluidSim_warp_blender51/fspt/kernels.py
5. tests/render/test_fspt_material_translation.py
6. tests/render/test_fspt_backend_boundary.py

## Work steps

1. Bind the required image types, interpolation and extension modes from the native inventory; create known texel/border/seam fixtures.
2. Snapshot or retain qualified immutable image pixels and implement sampling for those modes through existing backend ownership.
3. Handle missing/unavailable image data with a named material/image diagnostic; do not substitute a neutral texture.
4. Invalidate shading when image contents or sampling options change, and test retirement while old frames remain in flight.

## Proven completion gate

1. Known texel/border/UV-seam samples match the frozen independent sampler reference.
2. Reloaded/replaced images produce a new shading identity; old jobs retain their original image owner safely.
3. Every required sampling mode has a receipt and malformed dimensions/nonfinite content fail before dispatch.

## Outputs

1. FSPT-143 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-143.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-143.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/backend.py
3. file:fluidSim_warp_blender51/fspt/contracts.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_backend_boundary.py
6. file:tests/render/test_fspt_material_translation.py
7. writer:appearance-scene
8. writer:fspt-backend
9. writer:fspt-contracts
10. writer:fspt-integrator

**Negative control:** Replace source image pixels after submission and request a missing packed/external image; old pixels must remain stable and the missing image must fail explicitly.

**If the gate fails:** Keep this task and dependent compatibility rows open. Retain the failing control and original evidence, identify the deepest shared owner and affected sibling route, then repair only the demonstrated defect; a required unsupported feature is not a passing exclusion.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
