# FSPT-171 — Qualify whitewater and emissive lighting together

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Species visibility, opacity and emissive/indirect response need a native joint optical reference. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-162](FSPT-162.md), [FSPT-163](FSPT-163.md), [FSPT-165](FSPT-165.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 90–240 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Existing owned certified native runner, private profile/extensions and storage hooks
4. FSPT-129 reference/mask/statistical adapters; immutable fixture recipe and independent seed groups

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tests/acceptance/blender_whitewater_truth_acceptance.py
3. tests/acceptance/blender_fspt_acceptance.py
4. tools/gate/fspt_contract.py

## Work steps

1. Freeze a real required-channel fixture containing liquid, foam, spray, bubbles and emissive lighting with explicit selected materials.
2. Generate independent species masks and converged same-build references before candidate images.
3. Render each species on/off control and the joint scene through the actual CUDA route.
4. Check mixing/occlusion/emission and preserve both raw images and species/source receipts.

## Proven completion gate

1. All requested visible species have nonempty independently attributable coverage and correct selected opacity/emission.
2. No aggregate/species duplication or silent omission occurs; combined radiance remains finite and unclamped.
3. Historical hidden-whitewater supported-Glass smoke is not used as this proof.

## Outputs

1. FSPT-171.whitewater-emissive-proof-manifest.json
2. FSPT-171.species-masks-and-raw-images

## Evidence to submit

1. Per-task fixture/generator/material/camera/light/mask SHA256 manifest
2. Per-task original Cycles converging pair, raw linear FSPT arrays/EXR and unedited screenshots
3. Per-task reference/candidate/control metrics with 99% intervals and terminal native/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. native:blender
2. native:gpu
3. native:windows-gpu
4. writer:appearance-fixtures

**Negative control:** Omit one species or count its emission twice while keeping other channels correct; masks and radiance controls must fail.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
