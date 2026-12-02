# FSPT-640 — Perform independent optical and visual review of the immutable final candidate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | VR — Vision-capable frontier, medium/large, high reasoning |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Visual/optical fidelity needs an independent vision-capable reviewer alongside numerical evidence. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-533](FSPT-533.md), [FSPT-534](FSPT-534.md), [FSPT-637](FSPT-637.md), [FSPT-639](FSPT-639.md) |
| Advisory effort | [60, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Same immutable final product/verifier/Windows+Linux packages, raw/converged images, masks, temporal originals and exact reproduction commands.

## Files / inspected seams

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
2. tests/render/fixtures/fspt_acceptance_contract_v1.json
3. docs/fspt/CURRENT_QUALIFICATION_STATUS.md

## Work steps

1. Review required materials/lights/media/whitewater, thin detail, caustics, Final DOF/motion blur and actual pass/color/alpha/sequence output independently of implementers.
2. Inspect numerical definitions, frozen masks/reference convergence and uncertainty alongside original Live/Paused/Final and temporal captures.
3. Score reflection/refraction, absorption, thin detail, caustics, temporal stability and responsiveness on the frozen0–5 rubric.
4. Submit findings before seeing reviewer B’s findings and bind all observations to the same immutable candidate; request affected repairs/rechecks if needed.

## Proven completion gate

1. Each required rubric dimension scores≥4/5 and no critical optical defect remains.
2. All numerical/reference/temporal/compatibility requirements and installed output rows are present; attractive imagery cannot waive a failed gate.
3. Review is independent and names the exact same final candidate/package set as reviewer B.

## Outputs

1. independent-optical-review.json

## Evidence to submit

1. independent-optical-review.json
2. scored-originals-and-reference-index.json
3. optical-finding-dispositions.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6–9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json quality.visual_rubric
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Agent responsibilities; Production readiness

## Shared resource locks

1. independent-optical-review

**Negative control:** A polished still with missing Live recording/whitewater/caustic mask or a visually acceptable but numerically failing result cannot receive final acceptance.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
