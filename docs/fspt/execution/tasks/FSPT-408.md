# FSPT-408 — Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Execute an already frozen, independently accepted runner and exact instance protocol; collect original evidence and stop on failure. A frontier medium model with high reasoning is suitable for this bounded execution. Causal repair, interpretation changes and final acceptance require the independent FD reviewer or a new task. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-317](FSPT-317.md), [FSPT-314](FSPT-314.md) |
| Advisory effort | [60, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "mode": "FINAL",
  "profile": "final_native1080p_spp1024",
  "source_workload": "ANIMATED_CACHE",
  "tier": 1000000,
  "renderer_solver_steps_allowed": 0
}
```

## Inputs

1. Frozen native1080p profile, all required tier sources and converged references/masks; exact owned state.
2. Execute only this named instance: {"mode": "FINAL", "profile": "final_native1080p_spp1024", "renderer_solver_steps_allowed": 0, "source_workload": "ANIMATED_CACHE", "tier": 1000000}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Freeze this exact owned ANIMATED_CACHE tier1000000 source state and final_native1080p_spp1024 on the observed native candidate.
2. Render only this instance at native1920×1080, seed31 and12 total scattering events with the profile’s fixed samples and history/clamp/adaptation/upscaling OFF.
3. Measure completion, resources, controls/cancel and exact state restoration; compare the resulting raw image to its frozen independently converged reference and masks.
4. Retain this instance’s raw/reference/error/clock/resource and terminal records without launching sibling tier/source rows.

## Proven completion gate

1. Ordinary/caustic NMAE ≤0.05/0.10, thin precision and recall ≥0.95 and all applicable analytic/temporal/99%-confidence limits pass.
2. Render state/frame is exact and renderer-driven solver step count is zero; invalidating edits reset affected history.
3. Native resolution, samples, total scattering cap and all frozen settings are unchanged; combined memory/resource behavior remains within applicable frozen limits.
4. Completed timing is reported without inventing a 24/30-FPS target for Paused or Final; DOF/motion-blur product endpoints remain separate required optics gates.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-421_animated_cache_1000000/profile-result.json
2. FSPT-421_animated_cache_1000000/raw-reference-errors.json
3. FSPT-421_animated_cache_1000000/resource-clock-journal.json
4. FSPT-421_animated_cache_1000000/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §4; §6–8
2. tests/render/fixtures/fspt_acceptance_contract_v1.json profiles/quality/export
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Phases P4/P5

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. windows-blender-owned-job

**Negative control:** Render a stale source frame or change the profile sample count/resolution while retaining its ID; verifier rejects the output.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
