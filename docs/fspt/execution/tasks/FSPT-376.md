# FSPT-376 — Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, DISCONTINUOUS_CUT

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-317](FSPT-317.md), [FSPT-316](FSPT-316.md) |
| Advisory effort | [60, 180] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "workload": "ANIMATED_CACHE",
  "profile": "live_native1080p_spp4",
  "case": "DISCONTINUOUS_CUT",
  "matched_demand_replay": false,
  "representative_tier": "one-million-triangle fixed / frozen 500k-particle-origin dynamic; exact mapping frozen in FSPT-289"
}
```

## Inputs

1. Frozen scenario matrix and actual adaptive scheduler; no replayed-demand substitution.
2. Execute only this named instance: {"case": "DISCONTINUOUS_CUT", "matched_demand_replay": false, "profile": "live_native1080p_spp4", "representative_tier": "one-million-triangle fixed / frozen 500k-particle-origin dynamic; exact mapping frozen in FSPT-289", "workload": "ANIMATED_CACHE"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Preflight this one actual-scheduler instance: ANIMATED_CACHE, live_native1080p_spp4, DISCONTINUOUS_CUT, with exact fixture/reference/profile/runtime identity and adequate admission budget.
2. Exercise only the declared camera/light/material scenario through the public workflow using the real adaptive scheduler, without replayed optional demand.
3. Record edit-to-first-correct-image, actual draw, cancellation acknowledgment, controls usable and later GPU drain separately; correlate raw images and original visible observation.
4. Validate this case’s invalidation/quality, bounded ownership and applicable freshness/interaction metrics; retain its independent terminal receipt.

## Proven completion gate

1. Only this exact workload/profile/scenario result is accepted; incompatible history is cleared before the next new result.
2. p95 edit-to-first-correct-image≤100ms, cancel acknowledgment≤250ms and controls usable≤1s; GPU drain is measured separately.
3. Exact profile image/temporal quality and bounded work pass; no stale/repeated image is relabeled fresh or recurring renderer work retained after consumers leave.
4. Fixed/cache image throughput is labeled by its source semantics and never promoted to newly solved Live throughput.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, DISCONTINUOUS_CUT.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-419_animated_cache_spp4_discontinuous_cut/interaction-result.json
2. FSPT-419_animated_cache_spp4_discontinuous_cut/input-image-draw-journal.json
3. FSPT-419_animated_cache_spp4_discontinuous_cut/originals.json
4. FSPT-419_animated_cache_spp4_discontinuous_cut/quality-and-resource-results.json
5. FSPT-419_animated_cache_spp4_discontinuous_cut/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4–6
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/joint_live
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C5/C6/C11/C12

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. windows-blender-owned-job

**Negative control:** Delay an incompatible old result across the declared edit/cut or an invalidating control; it cannot qualify as the first correct image.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
