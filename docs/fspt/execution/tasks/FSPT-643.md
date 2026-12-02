# FSPT-643 — Reconcile review closure and reseal the final evidence identity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Findings and candidate changes must lead to scoped requalification, not stale review inheritance. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-640](FSPT-640.md), [FSPT-641](FSPT-641.md) |
| Advisory effort | [35, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Both independent review reports, disposition records and exact final source/verifier/package/artifact hashes.

## Files / inspected seams

1. docs/fspt/CURRENT_QUALIFICATION_STATUS.md
2. tools/gate/fspt_evidence.py
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md

## Work steps

1. Verify reviewers independently assessed the same immutable candidate and every finding has severity, owner, impact and resolution/disposition.
2. If any required repair changed product/verifier/package inputs, reopen its relevant implementation task and rerun affected gates plus required final gates before sealing.
3. Require the relevant independent reviewer to recheck the changed candidate and preserve earlier report identities/failures.
4. Seal the final evidence index only after mandatory failures and critical/high defects are resolved; lower severity cannot waive a required gate.

## Proven completion gate

1. Both final independent reviews pass the identical sealed candidate and every required finding is closed with supporting evidence.
2. No stale package, timing, visual or review result is carried across an invalidating source/runtime/verifier change.
3. No blanket rerun occurs merely because unrelated master moved; every requalification has an input/claim-scope reason or mandatory final gate.

## Outputs

1. final-review-closure.json
2. final-evidence-identity.json

## Evidence to submit

1. final-review-closure.json
2. final-evidence-identity.json
3. review-recheck-history.json

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Parallel work and handoff discipline; Production readiness
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. AGENTS.md — no policy-drift refresh

## Shared resource locks

1. final-evidence-seal

**Negative control:** Change one package/verifier hash after review without renewed affected evidence; sealing fails.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
