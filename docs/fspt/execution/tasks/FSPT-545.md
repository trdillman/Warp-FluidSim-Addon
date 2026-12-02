# FSPT-545 — Supported native Linux installed repetition of FIXED 1,000,000 triangles, live_native1080p_spp4; one complete independent balanced-trial set

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-324](FSPT-324.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "source_instance": "FSPT-324",
  "same_frozen_gates": true,
  "frozen_source_parameters": {
    "workload": "FIXED",
    "tier": 1000000,
    "primary_authored": false,
    "profile": "live_native1080p_spp4",
    "order": [
      "A-B-C-D",
      "D-C-B-A",
      "A-B-C-D",
      "D-C-B-A"
    ],
    "warmup_per_lane": 120,
    "measured_per_lane_min": 600,
    "soak_seconds_min": null
  }
}
```

## Inputs

1. Frozen Linux support/route matrix, native installed identity and exact source-equivalent fixtures/references/profiles.
2. The Linux functional ≥600-second soak binds the same exact installed authored-profile performance-soak receipt from FSPT-567 only if all functional assertions, visual coverage, quality and candidate inputs match; otherwise materialize a separate explicitly justified native instance.
3. Execute only this named instance: {"platform": "linux_x64", "same_frozen_gates": true, "source_instance": "FSPT-324"}. Sibling instances have separate task IDs, evidence and verdicts.
4. Frozen source instance: FSPT-324. Re-execute the same applicable gate through the exact fresh installed package; source results cannot fill an installed receipt.

## Files / inspected seams

1. tests/acceptance/blender_fspt_live_acceptance.py
2. tests/acceptance/blender_fspt_async_live_acceptance.py
3. tests/acceptance/blender_fspt_async_viewport_acceptance.py
4. tools/gate/fspt_evidence.py
5. tools/gate/fspt_contract.py
6. PROPOSED: tools/profiling/profile_fspt_joint.py
7. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
8. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
9. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Verify the exact fresh Linux installed package, loaded Python/native payloads and supported runtime. Preflight only this FIXED/live_native1080p_spp4 instance: exact source/verifier/fixture/reference/runtime/device/loaded-path identities and its reviewed startup/execution/drain budget.
2. Run this instance’s four complete balanced trial sequences A-B-C-D, D-C-B-A, A-B-C-D, D-C-B-A; preserve120 warmup and≥600 measured completed work units per lane, with≥600 newly traced D images for FIXED and no tracing in A/B/C.
3. Record fixed completed tracing or actual validated-cache advances with explicit loop IDs; do not label these as newly solved Live states.
4. Evaluate this instance’s raw quality/clock/resource/demand receipts, inspect genuine viewport delivery, preserve all failures and reconcile its owned terminal state.

## Proven completion gate

1. For this instance, four complete paired trial sequences use A-B-C-D, D-C-B-A, A-B-C-D, D-C-B-A; every lane has 120 warmup and ≥600 measured completed states/images.
2. Solver/surface/native-output fingerprints and B/C/D recorded demand match; cold startup and allocation growth are separate; actual settings remain native1080p, seed31 and 12 total scattering events.
3. Simultaneous measured D imagery passes Live ordinary/caustic NMAE ≤0.10/0.20, thin precision/recall ≥0.95, frozen analytic/temporal limits, nonempty independent masks and required 99% confidence bounds.
4. All raw trials, completed clocks, content/image/presentation identities, capacity peaks, originals and conclusive uncontaminated terminal records exist; missing/duplicate/contaminated trials cannot pass.
5. Every counted image is newly completed tracing at exact quality; no fresh-solver-state or simulation-throughput claim is made from fixed geometry.
6. This exact FIXED 1,000,000-triangle profile has its own measured newly traced image rate, nearest-rank p95 interval, quality result and truthful ≥30 images/s / ≤33⅓ ms feasibility verdict. A below-target measurement is not a passing realtime profile; no sibling result is borrowed. The parent matrix separately enforces that at least one quality-passing profile meets the frozen target.
7. For FIXED, ≥600 newly traced completed images applies to trace-enabled D; A/B/C record the matched scheduled work/completion units and never claim traced output. Freeze this attribution in the reviewed adapter without enabling forbidden tracing in A/B/C or lowering D counts.
8. This is an actual Linux installed result bound to the frozen package; source-only or other-platform evidence cannot substitute.
9. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.
10. Every observation binds the actual fresh installed package, loaded module/native bytes, platform and private runtime. A source-only or other-platform pass is rejected.

## Outputs

1. One independently reviewable result for this exact instance: Supported native Linux installed repetition of FIXED 1,000,000 triangles, live_native1080p_spp4; one complete independent balanced-trial set.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-637_source_049_live_native1080p_spp4/raw-trials.json
2. FSPT-637_source_049_live_native1080p_spp4/contract-evaluation.json
3. FSPT-637_source_049_live_native1080p_spp4/quality-reference-mask-bindings.json
4. FSPT-637_source_049_live_native1080p_spp4/original-visuals-manifest.json
5. FSPT-637_source_049_live_native1080p_spp4/terminal-history.json
6. installed-payload-manifest.json
7. fresh-process-runtime.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

1. linux-blender-owned-job
2. native-gpu-exclusive
3. native:gpu
4. private-installation

**Negative control:** Controlled false-freshness/demand/clock cases from FSPT-315 must reject; a trial with repeated pixels, missing D output or contamination never contributes to a pass.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
