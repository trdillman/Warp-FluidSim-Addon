# FSPT-629 — Supported native Linux installed repetition of Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | LINUX_GPU |
| Required baseline | True |
| Dependencies | [FSPT-536](FSPT-536.md), [FSPT-408](FSPT-408.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "linux_x64",
  "source_instance": "FSPT-408",
  "same_frozen_gates": true,
  "frozen_source_parameters": {
    "mode": "FINAL",
    "profile": "final_native1080p_spp1024",
    "source_workload": "ANIMATED_CACHE",
    "tier": 1000000,
    "renderer_solver_steps_allowed": 0
  }
}
```

## Inputs

1. Frozen Linux support/route matrix, native installed identity and exact source-equivalent fixtures/references/profiles.
2. The Linux functional ≥600-second soak binds the same exact installed authored-profile performance-soak receipt from FSPT-567 only if all functional assertions, visual coverage, quality and candidate inputs match; otherwise materialize a separate explicitly justified native instance.
3. Execute only this named instance: {"platform": "linux_x64", "same_frozen_gates": true, "source_instance": "FSPT-408"}. Sibling instances have separate task IDs, evidence and verdicts.
4. Frozen source instance: FSPT-408. Re-execute the same applicable gate through the exact fresh installed package; source results cannot fill an installed receipt.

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

1. Verify the exact fresh Linux installed package, loaded Python/native payloads and supported runtime. Freeze this exact owned ANIMATED_CACHE tier1000000 source state and final_native1080p_spp1024 on the observed native candidate.
2. Render only this instance at native1920×1080, seed31 and12 total scattering events with the profile’s fixed samples and history/clamp/adaptation/upscaling OFF.
3. Measure completion, resources, controls/cancel and exact state restoration; compare the resulting raw image to its frozen independently converged reference and masks.
4. Retain this instance’s raw/reference/error/clock/resource and terminal records without launching sibling tier/source rows.

## Proven completion gate

1. Ordinary/caustic NMAE ≤0.05/0.10, thin precision and recall ≥0.95 and all applicable analytic/temporal/99%-confidence limits pass.
2. Render state/frame is exact and renderer-driven solver step count is zero; invalidating edits reset affected history.
3. Native resolution, samples, total scattering cap and all frozen settings are unchanged; combined memory/resource behavior remains within applicable frozen limits.
4. Completed timing is reported without inventing a 24/30-FPS target for Paused or Final; DOF/motion-blur product endpoints remain separate required optics gates.
5. This is an actual Linux installed result bound to the frozen package; source-only or other-platform evidence cannot substitute.
6. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.
7. Every observation binds the actual fresh installed package, loaded module/native bytes, platform and private runtime. A source-only or other-platform pass is rejected.

## Outputs

1. One independently reviewable result for this exact instance: Supported native Linux installed repetition of Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-637_source_066_animated_cache_1000000/profile-result.json
2. FSPT-637_source_066_animated_cache_1000000/raw-reference-errors.json
3. FSPT-637_source_066_animated_cache_1000000/resource-clock-journal.json
4. FSPT-637_source_066_animated_cache_1000000/terminal.json
5. installed-payload-manifest.json
6. fresh-process-runtime.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Production readiness and evidence

## Shared resource locks

1. linux-blender-owned-job
2. native-gpu-exclusive
3. native:gpu
4. private-installation

**Negative control:** Render a stale source frame or change the profile sample count/resolution while retaining its ID; verifier rejects the output.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
