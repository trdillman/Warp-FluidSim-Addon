# FSPT-063 — Adjudicate ordinary GPU bridge readiness

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An independent FD reviewer must connect evidence to claims and reject scope inflation. |
| Phase / milestones | M2 / M2 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-039](FSPT-039.md), [FSPT-049](FSPT-049.md), [FSPT-054](FSPT-054.md), [FSPT-055](FSPT-055.md), [FSPT-058](FSPT-058.md), [FSPT-059](FSPT-059.md), [FSPT-062](FSPT-062.md) |
| Advisory effort | [45, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/blender/fspt_device_runtime.py
2. fluidSim_warp_blender51/blender/fspt_device_scene.py
3. fluidSim_warp_blender51/sim/device_surface.py
4. fluidSim_warp_blender51/fspt/surface_pool.py
5. docs/fspt/CURRENT_QUALIFICATION_STATUS.md

## Work steps

1. Reconcile candidate hashes across ordinary activation, demand, semantics and lifetime evidence without borrowing historical component passes.
2. Independently trace one successful GPU state and one deliberate evaluated fallback from authoritative source through owned packet to completed image.
3. Record the exact supported ordinary-route matrix and the remaining optical/performance/installed obligations in the existing qualification record.

## Proven completion gate

1. Every claimed ordinary route has current source/native parity and lifetime evidence.
2. Unsupported modifiers/channels retain explicit evaluated fallback; no historical controlled selection substitutes for ordinary activation.
3. The decision claims M2 core route scope only; it cannot certify full appearance, performance or installation.

## Outputs

1. Adjudicate ordinary GPU bridge readiness implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-063/m2-core-decision.json
2. artifacts/fspt-execution/FSPT-063/independent-route-trace.md

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. ledger:qualification

**Negative control:** Present a historical controlled-selection receipt or a current receipt missing attribute parity as ordinary-route evidence; the review must reject that claim.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
