# FSPT-017 — Repair the demonstrated uninstall failure

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Causal reasoning or correctness across runtime ownership boundaries. |
| Phase / milestones | P3 / M5, M7 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-015](FSPT-015.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. tools/release/install_local.py
2. EXTERNAL: source-bound controller and capture helper discovered from E:/Codex/FSPT-PostP0-20261201
3. tests/repo/test_install_local.py

## Work steps

1. Trace the failing common owner and freeze a reproducing regression with an unaffected comparison.
2. Implement only the evidenced correction in the owned installer/controller seam.
3. Verify failures still propagate and resource cleanup remains attributable.

## Proven completion gate

1. A causal regression demonstrates failure before the repair and success after.
2. The repair does not disable global instrumentation, admission or package checks.
3. Unproven mechanism blocks this task; it is not replaced by repeated successful trials.

## Outputs

1. uninstall-repair.patch

## Evidence to submit

1. uninstall-repair.patch
2. uninstall-before.log
3. uninstall-after.log
4. uninstall-scope-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

1. external:discovered-controller-or-gateway
2. file:tests/repo/test_install_local.py
3. file:tools/release/install_local.py

**Negative control:** Reach the named fault or counterexample in a disposable owned control; reject it for the intended reason and retain the failing receipt.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
