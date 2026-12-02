# FSPT-212 — Evaluate one advanced caustic sampler after a measured baseline bottleneck

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Research can test a concrete variance/cost hypothesis but cannot silently replace the required baseline. |
| Phase / milestones | P4 optional research / P4 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-129](FSPT-129.md), [FSPT-177](FSPT-177.md), [FSPT-178](FSPT-178.md), [FSPT-185](FSPT-185.md) |
| Advisory effort | 120–240 bounded experiment |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (authorization):** Only after retained baseline measurements identify a specific caustic bottleneck and the lead authorizes this bounded experiment; not a prerequisite for required task execution.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Immutable baseline caustic attribution and a bounded experiment proposal
4. A retained terminal FSPT-182 baseline measurement, which may be FAILED; failure evidence permits research but never closure

## Files / inspected seams

1. fluidSim_warp_blender51/fspt/kernels.py
2. tests/render/test_fspt_sampling.py
3. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py

## Work steps

1. Select one specific measured caustic bias/variance/cost hypothesis from retained baseline evidence and define a bounded isolated experiment.
2. Freeze equal geometry/quality/path/memory settings and raw history-disabled comparison before implementing the experimental sampler.
3. Compare receiver energy, spatial error, uncertainty, total GPU/solver cost and memory against the current baseline; any native measurements use existing exclusive admission.
4. Report adopt/reject evidence to the lead; production/backend/profile changes require their concrete reviewed decision and full affected qualification.

## Proven completion gate

1. Research is labeled optional and cannot close a failed mandatory caustic/profile row by itself.
2. Candidate estimates obey the same energy/reference/99% uncertainty controls and no hidden quality reduction.
3. An adoption proposal states exact source/interface/runtime changes and measured benefit, with no claimed product pass.

## Outputs

1. FSPT-212.caustic-research-decision.md

## Evidence to submit

1. FSPT-212 baseline/candidate raw reference comparison, measured cost and memory receipt if native work is admitted
2. FSPT-212.caustic-research-decision.md: independent review and explicit adopt/reject rationale

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#rendering-algorithms-and-optimization-order
2. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6

## Shared resource locks

1. research:isolated-caustic-branch
2. writer:fspt-integrator

**Negative control:** Use a biased energy estimator or lower resolution only for the experimental arm; the matched comparison must reject.

**If the gate fails:** Reject or archive the experiment without altering production defaults or frozen requirements. Keep required caustic acceptance open if still unmet.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
