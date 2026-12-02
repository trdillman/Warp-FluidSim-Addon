# FSPT-092 — Decide whether to retain the conditional RTX candidate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A backend decision trades numerical correctness, architecture and distribution, requiring independent FD adjudication. |
| Phase / milestones | M4 / M4 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-091](FSPT-091.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. docs/fspt/P0_RUNTIME_FEASIBILITY.md
2. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
3. fluidSim_warp_blender51/fspt/viewport_backend.py

## Work steps

1. Compare matched diagnostic quality, completed build-plus-trace cost, solver interference observations and dependency/maintenance footprint against the retained software reference.
2. Document any remaining full appearance, installed-package, platform and joint-performance prerequisites before product adoption.
3. Keep RTX disabled if parity/lifetime/value is unproven; propose a concrete candidate decision without changing runtime pins or release scope.

## Proven completion gate

1. The decision cites exact candidate evidence and distinguishes diagnostic feasibility from full product adoption.
2. No failed optical or lifecycle requirement is waived by faster traversal.
3. The reference backend remains available and selected when the conditional route is blocked or rejected.

## Outputs

1. Decide whether to retain the conditional RTX candidate implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-092/rtx-candidate-decision.json
2. artifacts/fspt-execution/FSPT-092/equivalent-diagnostic-cost-comparison.md

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#backend-decision
2. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#decision-and-alternatives
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#untested-assumptions-and-decision-gates

## Shared resource locks

1. ledger:backend-decision

**Negative control:** Supply faster trace-only timing while hiding build, copy or dependency costs; the comparison must reject it as incomplete.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
