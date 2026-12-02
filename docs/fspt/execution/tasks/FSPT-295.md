# FSPT-295 — Freeze the 1000000-particle authored Live fixture

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Live tiers must retain authoritative solver/source fidelity while meeting initial population targets. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | WIN_GPU |
| Required baseline | True |
| Dependencies | [FSPT-289](FSPT-289.md), [FSPT-123](FSPT-123.md) |
| Advisory effort | [60, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "initial_particles": 1000000,
  "count_tolerance": 0.05
}
```

## Inputs

1. Authoritative Domain/source settings and 100k/500k/1M particle tiers; ST-FLIP remains removed.
2. Execute only this named instance: {"count_tolerance": 0.05, "initial_particles": 1000000}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. PROPOSED: tools/fspt/build_qualification_fixtures.py
2. PROPOSED: tests/render/test_fspt_workload_fixtures.py
3. fluidSim_warp_blender51/blender/simulation_admission.py
4. fluidSim_warp_blender51/blender/cache_bake.py
5. demos/dam_break.blend
6. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
7. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Construct only this 1000000-initial-particle tier using authoritative Domain/source/solver APIs and frozen fidelity requirements.
2. Bind source/collider/solver/timestep/substep/surface/native-output settings and observe the actual initialized owned solver population.
3. Verify the initial population is between950000 and1050000; later changes must come only from this fixture’s frozen authored sources.
4. Freeze this fixture’s manifest and native terminal evidence; keep the primary authored Dam Break identity separate.

## Proven completion gate

1. This exact tier initializes through authoritative owned sources with 950000–1050000 particles inclusive.
2. Protected solver accuracy, timestep/substeps, source inputs, stateful effects and required native outputs remain unchanged.
3. No renderer-driven solver step or static/preloaded substitute initializes the tier; the primary authored fixture is not retuned.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Freeze the 1000000-particle authored Live fixture.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. live-1000000-fixture-manifest.json
2. live-1000000-population-settings.json
3. live-1000000-terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §1–3
2. tests/render/fixtures/fspt_acceptance_contract_v1.json workload_matrix/primary_live_fixture
3. AGENTS.md — Architecture ownership; Demo playback contract

## Shared resource locks

1. file:demos/dam_break.blend
2. file:fluidSim_warp_blender51/blender/cache_bake.py
3. file:fluidSim_warp_blender51/blender/simulation_admission.py
4. file:tests/render/test_fspt_workload_fixtures.py
5. file:tools/fspt/build_qualification_fixtures.py
6. native-gpu-exclusive
7. native:gpu
8. performance-fixture-writer
9. windows-blender-owned-job

**Negative control:** Mislabel a sibling-tier initial count or reduce protected fidelity to fit1000000; exact-tier validation rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
