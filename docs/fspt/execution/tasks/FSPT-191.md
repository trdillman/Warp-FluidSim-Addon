# FSPT-191 — Review optical imagery independently against the frozen rubric

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | VR — Vision-capable frontier, medium/large, high reasoning |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | An independent vision-capable reviewer must inspect actual raw/reference images and temporal evidence. |
| Phase / milestones | P4 / P4 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-186](FSPT-186.md), [FSPT-187](FSPT-187.md), [FSPT-188](FSPT-188.md), [FSPT-189](FSPT-189.md), [FSPT-190](FSPT-190.md) |
| Advisory effort | 60–120 |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. FSPT-186..061 immutable profile proof bundles and known-bad controls

## Files / inspected seams

1. tests/render/fixtures/fspt_acceptance_contract_v1.json
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md

## Work steps

1. Review the exact immutable candidate and manifest, original raw images and reference pairs from every required optical fixture/profile.
2. Inspect original temporal evidence alongside matched-frame errors, including thin details, bubbles/species, caustics and material/light edits.
3. Score reflection/refraction, absorption, thin detail, caustics, temporal stability and workflow responsiveness using the frozen 0–5 rubric.
4. Have an independent FD optical reviewer check analytic/statistical interpretation and issue a finding disposition with exact artifact references.

## Proven completion gate

1. Every category scores >=4/5 and no critical optical defect is present.
2. Visual judgment does not waive a failed numeric/native gate or a required missing fixture.
3. Reviewer identity differs from implementation owner; every finding links to original immutable evidence.

## Outputs

1. FSPT-191.visual-rubric.json
2. FSPT-191.optical-review.md

## Evidence to submit

1. FSPT-191.visual-rubric.json: six per-category scores and original artifact IDs
2. FSPT-191.optical-review.md: independent numerical/visual findings and controls

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

None beyond the runbook.

**Negative control:** Include a known bad thin-feature/caustic or stale-frame control in the review set and require correct identification before accepting the review.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
