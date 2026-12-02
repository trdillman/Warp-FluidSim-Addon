# FSPT-322 — FIXED 1,000,000 triangles, live_native1080p_spp1; one complete independent balanced-trial set

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-317](FSPT-317.md), [FSPT-291](FSPT-291.md), [FSPT-304](FSPT-304.md) |
| Advisory effort | [75, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "workload": "FIXED",
  "tier": 1000000,
  "primary_authored": false,
  "profile": "live_native1080p_spp1",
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
```

## Inputs

1. Frozen performance matrix, exact command/budget manifest, tier fixture/reference hashes and independently reviewed measurement harness.
2. Execute only this named instance: {"measured_per_lane_min": 600, "order": ["A-B-C-D", "D-C-B-A", "A-B-C-D", "D-C-B-A"], "primary_authored": false, "profile": "live_native1080p_spp1", "soak_seconds_min": null, "tier": 1000000, "warmup_per_lane": 120, "workload": "FIXED"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Preflight only this FIXED/live_native1080p_spp1 instance: exact source/verifier/fixture/reference/runtime/device/loaded-path identities and its reviewed startup/execution/drain budget.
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
8. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: FIXED 1,000,000 triangles, live_native1080p_spp1; one complete independent balanced-trial set.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-413_live_native1080p_spp1/raw-trials.json
2. FSPT-413_live_native1080p_spp1/contract-evaluation.json
3. FSPT-413_live_native1080p_spp1/quality-reference-mask-bindings.json
4. FSPT-413_live_native1080p_spp1/original-visuals-manifest.json
5. FSPT-413_live_native1080p_spp1/terminal-history.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/profiles/joint_live/protocol
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Solver overhead benchmark

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. performance-measurement
4. windows-blender-owned-job

**Negative control:** Controlled false-freshness/demand/clock cases from FSPT-315 must reject; a trial with repeated pixels, missing D output or contamination never contributes to a pass.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
