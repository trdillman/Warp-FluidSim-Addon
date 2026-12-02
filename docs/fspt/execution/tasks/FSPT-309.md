# FSPT-309 — Implement completed-state, image and presentation clock binding

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Freshness is defined by authoritative completion and independently completed image identity. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-297](FSPT-297.md), [FSPT-018](FSPT-018.md), [FSPT-033](FSPT-033.md) |
| Advisory effort | [70, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Existing solver completed_at, immutable image receipts, view_draw boundary and recorder clock mapping.

## Files / inspected seams

1. PROPOSED: tools/profiling/profile_fspt_joint.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. PROPOSED: tests/perf/test_fspt_joint_runner.py
4. docs/fspt/SOLVER_COMPLETION_CLOCK.md
5. tests/acceptance/blender_fspt_state_clock_acceptance.py
6. tests/acceptance/fspt_visibility_trace.py
7. tools/gate/fspt_contract.py

## Work steps

1. Capture state_ready_at from authoritative completed solver-state completed_at before optional surfacing/copy/build/tracing.
2. Join source/owner/epoch/frame/revision/generation, completed image and actual view_draw submission using one declared monotonic domain or calibrated conversion.
3. Fingerprint content only at capture/admitted audit boundaries; charge any FSPT-only instrumentation to D and avoid full-scene per-draw hashing.
4. Add controls for enqueue timestamps, publication-time substitution, nonfinite clocks, old epochs, repeated geometry/pixels and duplicate draws.

## Proven completion gate

1. Every counted Live state is independently completed, newly solved and actually submitted as a completed image at view_draw.
2. Age starts before all FSPT-induced work; publication readiness cannot replace completed_at.
3. Presentation is labeled draw submission, never physical scan-out; visible captures independently establish actual viewport delivery.

## Outputs

1. joint-clock-binding.diff
2. joint-clock-controls.json

## Evidence to submit

1. joint-clock-binding.diff
2. state-image-presentation-journal.json
3. clock-negative-controls.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4–5; §9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json protocol/joint_live
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C5/C6

## Shared resource locks

1. file:docs/fspt/SOLVER_COMPLETION_CLOCK.md
2. file:tests/acceptance/blender_fspt_joint_performance.py
3. file:tests/acceptance/blender_fspt_state_clock_acceptance.py
4. file:tests/acceptance/fspt_visibility_trace.py
5. file:tests/perf/test_fspt_joint_runner.py
6. file:tools/gate/fspt_contract.py
7. file:tools/profiling/profile_fspt_joint.py
8. performance-adapter-writer

**Negative control:** Advance counters and draw calls while freezing geometry/pixels; throughput verification rejects the false fresh-state claim.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
