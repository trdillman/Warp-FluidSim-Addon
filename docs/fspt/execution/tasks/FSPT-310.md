# FSPT-310 — Instrument combined VRAM and bounded work without omissions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Peak resource accounting must include retired generations and display/history capacity. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-297](FSPT-297.md), [FSPT-123](FSPT-123.md) |
| Advisory effort | [60, 130] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Existing allocation/capacity ledgers and observed physical VRAM identity.

## Files / inspected seams

1. PROPOSED: tools/profiling/profile_fspt_joint.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. PROPOSED: tests/perf/test_fspt_joint_runner.py
4. tests/acceptance/blender_allocation_accounting_acceptance.py
5. tests/gate/test_allocation_acceptance_controls.py

## Work steps

1. Bind observed physical VRAM and collect peak solver, renderer, scratch, candidate/replacement, retired, display and history allocations including capacity rather than only active counts.
2. Record two total geometry slots including retired generations, one in-flight trace quantum/device and one newest pending descriptor/view.
3. Record source-lease wait, indivisible copy/build work, device-wide waits and idle/disabled-consumer recurring work.
4. Test omitted-retired/scratch/history categories and delayed reader retirement; produce attribution without summing overlapping stage durations as serial cost.

## Proven completion gate

1. Peak combined VRAM contains every named category and is comparable to observed physical VRAM.
2. No buffer category is double-counted or silently excluded; opaque native allocations are explicitly measured or block the claim.
3. Bounded-work counters and no-active-consumer suppression remain inspectable on every measured row.

## Outputs

1. joint-memory-binding.diff
2. joint-memory-controls.json

## Evidence to submit

1. joint-memory-binding.diff
2. capacity-attribution-controls.json
3. memory-category-ledger.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4–5
2. tests/render/fixtures/fspt_acceptance_contract_v1.json joint_live
3. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507 — GPU lifetime and responsive presentation

## Shared resource locks

1. file:tests/acceptance/blender_allocation_accounting_acceptance.py
2. file:tests/acceptance/blender_fspt_joint_performance.py
3. file:tests/gate/test_allocation_acceptance_controls.py
4. file:tests/perf/test_fspt_joint_runner.py
5. file:tools/profiling/profile_fspt_joint.py
6. performance-adapter-writer

**Negative control:** Hold a retired generation and allocate display/history scratch; a report omitting either category fails integrity checks.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
