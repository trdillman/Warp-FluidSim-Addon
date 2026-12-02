# FSPT-177 — Prove Fresnel reflection probabilities at frozen confidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Statistical optical acceptance requires independent analytic bounds, not a loose mean estimate. |
| Phase / milestones | P4 / P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-166](FSPT-166.md), [FSPT-170](FSPT-170.md), [FSPT-129](FSPT-129.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | 60–120 plus measured tracing time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Existing owned certified native runner, private profile/extensions and storage hooks
4. FSPT-129 reference/mask/statistical adapters; immutable fixture recipe and independent seed groups

## Files / inspected seams

1. tests/render/test_fspt_sampling.py
2. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
3. tools/gate/fspt_contract.py

## Work steps

1. Exercise air↔water and air↔glass at normal, grazing and critical-angle neighborhoods through the real native transport.
2. Trace at least 1,048,576 stochastic rays per declared control design with independent seed groups.
3. Compare reflection counts to the unpolarized dielectric analytic solution using exact binomial 99% bounds.
4. Retain counts, seeds, analytic parameters, native provenance and the interval computation.

## Proven completion gate

1. Absolute Fresnel error estimate+uncertainty <=0.005.
2. 99% confidence half-width <=0.00125 and sample count >=1,048,576; point estimate alone cannot pass.
3. Both entering and exiting media and preserved smooth-Glass behavior are covered.

## Outputs

1. FSPT-177.fresnel-counts-and-confidence.json
2. FSPT-177.native-terminal.json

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

**Negative control:** Bias reflection probability beyond the bound or supply a too-small sample count/loose interval; the existing evaluator must reject.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
