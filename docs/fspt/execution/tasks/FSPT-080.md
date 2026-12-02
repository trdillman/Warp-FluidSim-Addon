# FSPT-080 — Adjudicate persistent-resource and refit adoption

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Adoption requires an independent FD reviewer who can distinguish measured optimization from weakened correctness. |
| Phase / milestones | M3 / M3 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-071](FSPT-071.md), [FSPT-077](FSPT-077.md), [FSPT-078](FSPT-078.md), [FSPT-079](FSPT-079.md) |
| Advisory effort | [45, 95] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/backend.py
2. fluidSim_warp_blender51/fspt/device_backend.py
3. fluidSim_warp_blender51/fspt/kernels.py
4. docs/fspt/CURRENT_QUALIFICATION_STATUS.md

## Work steps

1. Bind source and native evidence for per-asset queries, refit, failure recovery and capacity to one candidate.
2. Independently review equal-distance material winners and all old-reader mutation paths, preserving the aggregate rebuild oracle.
3. Record enabled update modes and measured benefits; leave a failed or nonbeneficial optimization disabled with its evidence.

## Proven completion gate

1. Only parity/lifetime-qualified per-asset/refit modes are enabled.
2. Exact mapping and tolerances are unchanged.
3. Buffer reuse alone cannot be used to mark per-asset acceleration/refit complete.

## Outputs

1. Adjudicate persistent-resource and refit adoption implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-080/m3-adoption-decision.json
2. artifacts/fspt-execution/FSPT-080/independent-asset-lifetime-review.md

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. ledger:qualification

**Negative control:** Offer passing upload counters without native tie parity or update-retirement proof; the adoption decision must reject it.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
