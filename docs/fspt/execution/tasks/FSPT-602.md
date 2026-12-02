# FSPT-602 — Supported native Linux installed repetition of Actual scheduler and interaction: LIVE, 1 spp, DISCONTINUOUS_CUT

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-381](FSPT-381.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "source_instance": "FSPT-381",
  "same_frozen_gates": true,
  "frozen_source_parameters": {
    "workload": "LIVE",
    "profile": "live_native1080p_spp1",
    "case": "DISCONTINUOUS_CUT",
    "matched_demand_replay": false,
    "representative_tier": "one-million-triangle fixed / frozen 500k-particle-origin dynamic; exact mapping frozen in FSPT-289"
  }
}
```

## Inputs

1. Frozen Linux support/route matrix, native installed identity and exact source-equivalent fixtures/references/profiles.
2. The Linux functional ≥600-second soak binds the same exact installed authored-profile performance-soak receipt from FSPT-567 only if all functional assertions, visual coverage, quality and candidate inputs match; otherwise materialize a separate explicitly justified native instance.
3. Execute only this named instance: {"platform": "linux_x64", "same_frozen_gates": true, "source_instance": "FSPT-381"}. Sibling instances have separate task IDs, evidence and verdicts.
4. Frozen source instance: FSPT-381. Re-execute the same applicable gate through the exact fresh installed package; source results cannot fill an installed receipt.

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

1. Verify the exact fresh Linux installed package, loaded Python/native payloads and supported runtime. Preflight this one actual-scheduler instance: LIVE, live_native1080p_spp1, DISCONTINUOUS_CUT, with exact fixture/reference/profile/runtime identity and adequate admission budget.
2. Exercise only the declared camera/light/material scenario through the public workflow using the real adaptive scheduler, without replayed optional demand.
3. Record edit-to-first-correct-image, actual draw, cancellation acknowledgment, controls usable and later GPU drain separately; correlate raw images and original visible observation.
4. Validate this case’s invalidation/quality, bounded ownership and applicable freshness/interaction metrics; retain its independent terminal receipt.

## Proven completion gate

1. Only this exact workload/profile/scenario result is accepted; incompatible history is cleared before the next new result.
2. p95 edit-to-first-correct-image≤100ms, cancel acknowledgment≤250ms and controls usable≤1s; GPU drain is measured separately.
3. Exact profile image/temporal quality and bounded work pass; no stale/repeated image is relabeled fresh or recurring renderer work retained after consumers leave.
4. Through the actual adaptive scheduler this Live case satisfies≥24 newly solved presented states/s, simulated/wall≥1, age p95/worst≤100/250ms, D/A wall/tail≤1.05 and combined VRAM≤80%, together with quality.
5. This is an actual Linux installed result bound to the frozen package; source-only or other-platform evidence cannot substitute.
6. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.
7. Every observation binds the actual fresh installed package, loaded module/native bytes, platform and private runtime. A source-only or other-platform pass is rejected.

## Outputs

1. One independently reviewable result for this exact instance: Supported native Linux installed repetition of Actual scheduler and interaction: LIVE, 1 spp, DISCONTINUOUS_CUT.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-637_source_064_live_spp1_discontinuous_cut/interaction-result.json
2. FSPT-637_source_064_live_spp1_discontinuous_cut/input-image-draw-journal.json
3. FSPT-637_source_064_live_spp1_discontinuous_cut/originals.json
4. FSPT-637_source_064_live_spp1_discontinuous_cut/quality-and-resource-results.json
5. FSPT-637_source_064_live_spp1_discontinuous_cut/terminal.json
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

**Negative control:** Delay an incompatible old result across the declared edit/cut or an invalidating control; it cannot qualify as the first correct image.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
