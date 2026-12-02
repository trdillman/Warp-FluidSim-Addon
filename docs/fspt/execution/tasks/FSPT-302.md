# FSPT-302 — Validated cache from the frozen 1000000-particle authored fixture; record actual mesh complexity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Cache throughput needs owned exact state provenance and explicit loops, distinct from live solving. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-295](FSPT-295.md), [FSPT-211](FSPT-211.md) |
| Advisory effort | [60, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "origin_initial_particles": 1000000,
  "cache_clip_states": 240,
  "loop_ids_required": true
}
```

## Inputs

1. Frozen Live tier settings and established authoritative cache/bake pipeline.
2. Execute only this named instance: {"cache_clip_states": 240, "loop_ids_required": true, "origin_initial_particles": 1000000}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. PROPOSED: tools/fspt/build_qualification_fixtures.py
2. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py
3. fluidSim_warp_blender51/blender/cache_bake.py
4. tests/acceptance/blender_animated_cache_playback_acceptance.py
5. tests/cache_io/test_source_frame_stamp.py
6. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
7. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Produce or recover only the authoritative cache sequence from the frozen1000000-particle-origin fixture through established Production Bake.
2. Validate exact cache/source/settings identity, integrity and source-frame mapping with the existing validator.
3. Freeze this clip’s geometry/camera/material settings and explicit cache/loop IDs; a240-state loop is allowed only as declared cache playback.
4. Retain this cache manifest, validation and native terminal evidence without generating other tier caches.

## Proven completion gate

1. This cache derives from the exact frozen1000000-particle-origin fixture and passes authoritative integrity/source-frame validation.
2. Repeated clip playback carries explicit loop IDs and is never labeled newly solved Live state.
3. The renderer does not advance the solver during cache playback and cannot manufacture cache identity.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Validated cache from the frozen 1000000-particle authored fixture; record actual mesh complexity.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. cache-from-1000000-manifest.json
2. cache-from-1000000-validation.json
3. cache-from-1000000-state-loop-map.json
4. cache-from-1000000-terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–5
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/protocol
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Solver overhead benchmark

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. owned-cache-fixtures
4. windows-blender-owned-job

**Negative control:** Corrupt this cache stamp, source-frame mapping or required loop ID; workload admission rejects this row.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
