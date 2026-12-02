# FSPT-168 — Integrate owned shutter sampling for camera and fixed-topology motion

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Time sampling must preserve exact identity and unbiased exposure independently of fluid remeshing. |
| Phase / milestones | P4 / P4, P5 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-130](FSPT-130.md), [FSPT-128](FSPT-128.md), [FSPT-164](FSPT-164.md) |
| Advisory effort | 90–180 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_scene.py
2. fluidSim_warp_blender51/fspt/contracts.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. fluidSim_warp_blender51/fspt/final_handoff.py
5. tests/render/test_fspt_camera.py
6. tests/render/test_fspt_sampling.py
7. tests/render/test_fspt_final_handoff.py

## Work steps

1. Add independent constant-velocity camera/rigid/deforming fixed-connectivity sample controls under the approved owner contract.
2. Capture immutable sample times/transforms through the existing owner and integrate exposure weights across the declared centered shutter.
3. Include shutter and sampled state identity in the Final key and preserve progressive RNG/sample indexing.
4. Test missing/late samples, cancellation and restoration without stepping the solver or interpolating unproven connectivity.

## Proven completion gate

1. Shutter covers -0.25..+0.25 frame at 24 Hz with normalized exposure energy.
2. Rigid/fixed-connectivity interpolation is used only where correspondence is proved; unavailable exact samples fail clearly.
3. Old reader lifetimes and Final arbitration remain intact and geometry capacity never exceeds two total slots.

## Outputs

1. FSPT-168 reviewed bounded outcome and proof receipt

## Evidence to submit

1. FSPT-168.result.json: candidate, verifier, commands, terminal outcomes and controls
2. FSPT-168.review.md: independent review and finding disposition

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. file:fluidSim_warp_blender51/blender/fspt_scene.py
2. file:fluidSim_warp_blender51/fspt/contracts.py
3. file:fluidSim_warp_blender51/fspt/final_handoff.py
4. file:fluidSim_warp_blender51/fspt/kernels.py
5. file:tests/render/test_fspt_camera.py
6. file:tests/render/test_fspt_final_handoff.py
7. file:tests/render/test_fspt_sampling.py
8. writer:appearance-scene
9. writer:final-handoff
10. writer:fspt-contracts
11. writer:fspt-integrator

**Negative control:** Use opening instead of centered shutter or reuse a static center sample while claiming motion blur; trajectory/exposure controls must fail.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
