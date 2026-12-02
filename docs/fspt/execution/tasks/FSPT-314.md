# FSPT-314 — Independent references/masks for ANIMATED_CACHE tier 1000000

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Reference convergence and independent masks must precede candidate measurement. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-302](FSPT-302.md), [FSPT-192](FSPT-192.md) |
| Advisory effort | [60, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "workload": "ANIMATED_CACHE",
  "tier": 1000000,
  "reference_start_spp": 4096,
  "reference_max_spp": 65536
}
```

## Inputs

1. Appearance owner’s qualified reference/uncertainty pipeline and exact frozen workload geometry/state inputs.
2. Execute only this named instance: {"reference_max_spp": 65536, "reference_start_spp": 4096, "tier": 1000000, "workload": "ANIMATED_CACHE"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. PROPOSED: tools/fspt/build_qualification_fixtures.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
4. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Bind only this instance’s exact frozen geometry/source-state/camera/material/light/scale and independent reference-geometry input.
2. Render same-certified-build Cycles references at4096 samples and double to at most65536, retaining this instance’s converging pair and independent seed groups.
3. Freeze this instance’s nonempty ordinary/caustic/thin/disocclusion masks and full hashes before its candidate comparison.
4. Record this reference’s99% uncertainty method and applicable profile bindings, or mark only this row Blocked if convergence/masks are insufficient.

## Proven completion gate

1. This exact workload/fixture reference converges within one quarter of applicable Final tolerance by≤65536spp, otherwise remains Blocked.
2. Its independent required masks are nonempty, immutable and frozen before candidate comparison; no failed candidate changes them.
3. Reference geometry/camera/scale/color/source-state identity and uncertainty procedure match this instance’s eventual measurement.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Independent references/masks for ANIMATED_CACHE tier 1000000.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-316_animated_cache_1000000/reference-manifest.json
2. FSPT-316_animated_cache_1000000/converging-pair.json
3. FSPT-316_animated_cache_1000000/seed-groups.json
4. FSPT-316_animated_cache_1000000/mask-hashes.json
5. FSPT-316_animated_cache_1000000/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6
2. tests/render/fixtures/fspt_acceptance_contract_v1.json quality
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Frozen image gates

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. performance-reference-writer
4. windows-blender-owned-job

**Negative control:** Use an unconverged or late-frozen reference/mask for this exact fixture; binding fails rather than borrowing another tier’s reference.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
