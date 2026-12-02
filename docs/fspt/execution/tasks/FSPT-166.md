# FSPT-166 — Track nested dielectric media and overlapping boundaries

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Correct glass-water-air transitions require explicit medium identity, orientation and overlap rules. |
| Phase / milestones | P4 / P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-153](FSPT-153.md), [FSPT-132](FSPT-132.md), [FSPT-164](FSPT-164.md) |
| Advisory effort | 120–240 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/contracts.py
2. fluidSim_warp_blender51/fspt/kernels.py
3. tests/render/test_fspt_sampling.py
4. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Freeze the required medium/boundary semantics from the inventoried glass-water-air and overlap fixtures, retaining geometric orientation separately from shading normals.
2. Add independent nested/exit/reentry/overlap tests with explicit eta_i/eta_t expectations before implementing traversal state.
3. Implement bounded medium tracking and physical IOR transitions without assuming every exit returns to air.
4. Test air bubbles, reversed/reflected geometry, crossing boundaries and overflow/invalid geometry refusal.
5. Document the scope of qualified overlap semantics; ambiguous required content remains a concrete owner decision.

## Proven completion gate

1. Glass→water→air and return paths use the correct successive IOR pair; no invented transmitted direction in TIR.
2. Shading normals do not change medium side and medium-state capacity is bounded with an explicit failure policy.
3. Every required overlap case has a deterministic expected transition trace.

## Outputs

1. FSPT-166 reviewed change and bounded outcome receipt

## Evidence to submit

1. FSPT-166.result.json: candidate, verifier, commands, exit codes, test/control outcomes
2. FSPT-166.review.md: independent review and finding dispositions

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. file:fluidSim_warp_blender51/fspt/contracts.py
2. file:fluidSim_warp_blender51/fspt/kernels.py
3. file:tests/acceptance/blender_fspt_optical_acceptance.py
4. file:tests/render/test_fspt_sampling.py
5. writer:fspt-contracts
6. writer:fspt-integrator

**Negative control:** Force every exit eta_t to air or use shading-normal face-forward state for boundary classification; nested/overlap controls must fail.

**If the gate fails:** Keep this requirement and dependents open. Retain raw failures, trace the deepest shared owner and a sibling path, implement only the evidenced correction and repeat affected controls. A plausible image or relaxed threshold cannot close the task.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
