# FSPT-277 — Same-candidate SDK/mesh capability review for attach_existing; selected RGBA subrow is required separately

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Successful bounded native probes need a capability-specific adoption decision, not transitive FSPT qualification. |
| Phase / milestones | Conditional gateway and native interop / LG4, LG5, M4 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-224](FSPT-224.md), [FSPT-261](FSPT-261.md), [FSPT-266](FSPT-266.md), [FSPT-272](FSPT-272.md) |
| Advisory effort | [40, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** attach_existing mesh route adoption is proposed.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Selected mode HOST/GEO/replay receipts; RGBA probe only if shared-image is proposed.
2. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Review only thisattach_existing SDK/mesh capability’s immutable source/wheel/adapter/API/verifier and terminal receipts.
2. Require same-candidate HOST3→0→3,GEO11 trials/three rounds/22 originals and post-retirement replay for this mode.
3. Assess measured product-integration/cost/packaging/compatibility implications and bind the existing route-decision receipt.
4. Record this exact bounded capability/adoption proposal without claiming full FSPT performance or installed readiness.

## Proven completion gate

1. Only thisattach_existing mesh bounded capability has complete native and terminal proof.
2. No other mode,transport or historical candidate supplies a missing result.
3. The review does not authorize a new runtime/architecture/scope change or claim unmeasured FSPT readiness.

## Outputs

1. One independently reviewable result for this exact instance: Same-candidate SDK/mesh capability review for attach_existing; selected RGBA subrow is required separately.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-232_attach_existing-capability-review.json
2. FSPT-232_attach_existing-adoption-proposal.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG4
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG5
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG6
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Untested assumptions and decision gates

## Shared resource locks

1. independent-gateway-review

**Negative control:** Substitute another mode/candidate or use mesh success as RGBA evidence; this capability review rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
