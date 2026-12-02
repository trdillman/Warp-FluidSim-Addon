# FSPT-422 — Independently adjudicate simultaneous joint performance and quality

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Only the full raw/native matrix can establish joint acceptance; arithmetic alone is insufficient. |
| Phase / milestones | Frozen joint performance and quality / M6, P3, P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-412](FSPT-412.md), [FSPT-413](FSPT-413.md), [FSPT-414](FSPT-414.md), [FSPT-415](FSPT-415.md), [FSPT-416](FSPT-416.md), [FSPT-417](FSPT-417.md), [FSPT-337](FSPT-337.md), [FSPT-338](FSPT-338.md), [FSPT-339](FSPT-339.md), [FSPT-340](FSPT-340.md), [FSPT-341](FSPT-341.md), [FSPT-342](FSPT-342.md), [FSPT-343](FSPT-343.md), [FSPT-344](FSPT-344.md), [FSPT-345](FSPT-345.md), [FSPT-418](FSPT-418.md), [FSPT-419](FSPT-419.md), [FSPT-420](FSPT-420.md), [FSPT-421](FSPT-421.md), [FSPT-318](FSPT-318.md) |
| Advisory effort | [60, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. All required per-instance raw trials, same-profile soaks, optics/reference/masks, actual scheduler and terminal records on one candidate.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. tools/gate/fspt_contract.py
4. PROPOSED: tools/profiling/profile_fspt_joint.py
5. PROPOSED: tests/acceptance/blender_fspt_joint_performance.py

## Work steps

1. Enumerate every required instance from FSPT-289 and recompute metrics directly from retained raw records using the frozen evaluator.
2. Inspect clock/content authenticity, native display correspondence, independent reference/mask timing, memory capacity attribution and sampled isolation.
3. Require all applicable quality/freshness/overhead/latency/memory results simultaneously per claimed row; retain separate fixed/cache/Live conclusions.
4. Record failed limiting stages and bounded repair recommendations without changing thresholds; export joint_passed only with complete mandatory coverage.

## Proven completion gate

1. All required profile/tier/scenario instances pass their exact frozen gates; Blocked/Not run/Failed/missing/duplicate cannot count as qualified.
2. Live: ≥24 new solved states/s, simulated/wall≥1, age p95/worst≤100/250ms, D/A wall and tail≤1.05, VRAM≤80% and quality/interaction pass together.
3. 1M fixed ≥30 new images/s with p95≤33⅓ms is reported only for qualifying profiles; 60 images/s and fixed/cache results never masquerade as Live throughput.
4. Independent review preserves contract_evaluation_only scope and binds genuine native evidence before qualification.

## Outputs

1. joint-performance-qualification.json
2. FSPT-422

## Evidence to submit

1. joint-performance-qualification.json
2. independent-performance-review.md
3. complete-required-row-index.json
4. failed-constraint-register.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §3–6; §9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json claim_boundary
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Performance budgets; Release acceptance

## Shared resource locks

1. independent-performance-review

**Negative control:** Drop one 1M-particle/4-spp result, replace a raw receipt with a different profile, or accept fast no-image output; the matrix verdict fails.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
