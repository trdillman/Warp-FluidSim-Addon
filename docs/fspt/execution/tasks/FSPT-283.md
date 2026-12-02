# FSPT-283 — Seal selected actual installed FSPT acquire_exclusive/rgba_shared_image evidence

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Final capability binding must not turn optional or missing rows into a global pass. |
| Phase / milestones | Conditional gateway and native interop / LG6, M7 |
| Environment | REVIEW |
| Required baseline | False |
| Dependencies | [FSPT-278](FSPT-278.md) |
| Advisory effort | [35, 80] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Existing route-decision receipt selects installed FSPT acquire_exclusive/rgba_shared_image.

## Exact instance

```json
{
  "mode": "acquire_exclusive",
  "transport": "rgba_shared_image"
}
```

## Inputs

1. All selected mode source/installed/native receipts and the exact final product/verifier/package identities.
2. Execute only this named instance: {"mode": "acquire_exclusive", "transport": "rgba_shared_image"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Inspect only this declaredacquire_exclusive/rgba_shared_image source/installed capability’s complete exact-candidate proof.
2. Check its authority/native/parity/public-workflow/original/terminal requirements and preserve earlier failures separately.
3. Record the precise qualified scope or this claim’s missing result; leave sibling modes/transports to their own instances.
4. Return this capability receipt to the aggregate gateway matrix without rerunning native work or making a baseline requirement.

## Proven completion gate

1. Thisacquire_exclusive/rgba_shared_image claim has all applicable unique passing source and installed receipts.
2. No model/direct-v1/other-mode/other-transport result substitutes for this claim; no unresolved required ownership defect remains.
3. Only this tested capability is exported; sibling and baseline claims retain separate results.

## Outputs

1. One independently reviewable result for this exact instance: Seal selected actual installed FSPT acquire_exclusive/rgba_shared_image evidence.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-219_acquire_exclusive_rgba_shared_image-qualification.json
2. FSPT-219_acquire_exclusive_rgba_shared_image-independent-review.md

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance

## Shared resource locks

1. independent-gateway-review

**Negative control:** Remove this selected route’s installed terminal or authority receipt; this capability cannot seal.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
