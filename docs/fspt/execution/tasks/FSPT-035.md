# FSPT-035 — Select a scoped representative fluid capture

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | VR — Vision-capable frontier, medium/large, high reasoning |
| Independent reviewer | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Why this model | Original visual evidence must be inspected alongside its numeric provenance. |
| Phase / milestones | P3 / M5, M7 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-033](FSPT-033.md) |
| Advisory effort | 15–45; native queue/startup/drain budget is additional and must be declared |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Named candidate and exact task predecessors; the frozen P0 contract; original failed attempts.

## Files / inspected seams

1. docs/fspt/EXPERIMENTAL_QUICKSTART.md

## Work steps

1. Inspect retained real-fluid originals and choose a recognizable frame with readable fluid shape and lighting.
2. Retain the untouched original and caption date, exact candidate/runtime/fixture/settings and Live versus paused scope.
3. Keep the project image Provisional until the declared workflow and visual review justify selection.

## Proven completion gate

1. The image is real FSPT output and its raw original/hash/provenance can be retrieved.
2. A still is not used as continuous Live or performance proof.
3. Historical canonical output remains preserved alongside the new candidate.

## Outputs

1. canonical-image-review.md

## Evidence to submit

1. canonical-image-review.md
2. original-fluid.png
3. image-provenance.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — December 2 checkpoint and Tasks 0–3
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — ordered completion work after P0

## Shared resource locks

None beyond the runbook.

**Negative control:** A generated image or stale unrelated render must be rejected as project evidence.

**If the gate fails:** Retain the exact failed or blocked attempt. Stop dependent work; do not widen limits, infer a cause from non-reproduction, or relabel another candidate. Report one evidence-led next action.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
