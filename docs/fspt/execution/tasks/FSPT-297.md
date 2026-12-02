# FSPT-297 — Implement matched A/B/C/D demand and workload adapters

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Attribution is invalid if optional surfacing is hidden in baseline A or demand differs. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-289](FSPT-289.md), [FSPT-123](FSPT-123.md) |
| Advisory effort | [75, 160] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Frozen source/solver/surface/output fingerprints and actual existing runner interfaces.

## Files / inspected seams

1. PROPOSED: tools/profiling/profile_fspt_joint.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. PROPOSED: tests/perf/test_fspt_joint_runner.py
4. tools/gate/fspt_contract.py
5. tests/render/test_fspt_acceptance_contract.py

## Work steps

1. Extend the existing qualification machinery with a bounded adapter: A retains disabled-renderer obligations; B adds only frozen optional final-surface demand; C adds capture/copy/acceleration; D adds renderer and actual display.
2. Record/replay the same optional demand in B/C/D with matching completed solved steps, solver/surface/required-output fingerprints and authored settings.
3. Keep cold compilation/startup and allocation growth separate; retain actual GPU stage events, source-lease delay, bytes/readbacks, skipped states and empirical marginal costs.
4. Test lane masking and falsified-demand controls; preserve stateful Waves/Sheet Detail, whitewater, stock outputs and independent bake behavior.

## Proven completion gate

1. A includes no new FSPT-only materialization, polling or instrumentation hidden as baseline work.
2. B/C/D replay identical declared optional demand and all lanes match authoritative solver/surface/native-output obligations.
3. C performs no tracing/reconstruction/presentation; D includes every FSPT-induced cost.

## Outputs

1. joint-lane-adapter.diff
2. joint-demand-controls.json

## Evidence to submit

1. joint-lane-adapter.diff
2. joint-demand-controls.json
3. lane-obligation-traces.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Solver overhead benchmark
3. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507 — Performance contract

## Shared resource locks

1. file:tests/acceptance/blender_fspt_joint_performance.py
2. file:tests/perf/test_fspt_joint_runner.py
3. file:tests/render/test_fspt_acceptance_contract.py
4. file:tools/gate/fspt_contract.py
5. file:tools/profiling/profile_fspt_joint.py
6. performance-adapter-writer

**Negative control:** Move added surfacing into A or omit B/C demand while leaving D enabled; runner verification rejects the comparison.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
