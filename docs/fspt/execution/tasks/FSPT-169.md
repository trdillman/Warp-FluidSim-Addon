# FSPT-169 — Apply depth-dependent absorption in meter-based media

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Absorption depends on traveled distance and current medium, not per-boundary tint multiplication. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. tests/render/test_fspt_material_translation.py
5. tests/render/test_fspt_sampling.py
6. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Bind required absorption nodes/coefficients and scene-unit conversion to meters/inverse meters.
2. Add Beer–Lambert reference controls at multiple slab thicknesses and nested medium segments.
3. Accumulate attenuation over actual traveled distance in each active medium, preserving zero-absorption and clear-glass limits.
4. Verify translated/scaled fixtures and surface color versus interior absorption remain separate.

## Proven completion gate

1. Transmitted-energy relative error <=0.02 under the frozen max(|reference|,0.01) denominator and uncertainty rule in native qualification.
2. Doubling physical thickness changes absorption according to the independent exponential reference.
3. No per-interface color shortcut substitutes for depth dependence.

## Outputs

1. FSPT-169 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-169.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-169.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/kernels.py
4. file:tests/acceptance/blender_fspt_optical_acceptance.py
5. file:tests/render/test_fspt_material_translation.py
6. file:tests/render/test_fspt_sampling.py
7. writer:appearance-scene
8. writer:fspt-integrator

**Negative control:** Apply tint only once per interface or ignore scene-unit scaling; thickness and nested-segment controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
