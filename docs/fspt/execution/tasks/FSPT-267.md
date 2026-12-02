# FSPT-267 — Post-retirement replay for acquire_exclusive

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A deterministic independent replay checks completeness after native resources are gone. |
| Phase / milestones | Conditional gateway and native interop / LG5 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-227](FSPT-227.md), [FSPT-262](FSPT-262.md) |
| Advisory effort | [25, 60] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** acquire_exclusive mesh route is selected.

## Exact instance

```json
{
  "mode": "acquire_exclusive"
}
```

## Inputs

1. Per-selected-mode FSPT-262 or FSPT-266 passing originals and terminal records; instance dependencies enforce the applicable mode.
2. Execute only this named instance: {"mode": "acquire_exclusive"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Confirm thisacquire_exclusive GEO run’s exact process/listener/lease disposition is terminal before independent replay.
2. Recompute the hashes of this run’s22 raw/PNG originals and replay its recovered mesh verifier without live producer resources.
3. Check exactly11 distinct trials,three ownership rounds and thisacquire_exclusive run’s same-candidate HOST/wheel/helper bindings.
4. Reject copied altered/missing/duplicate artifacts and retain this mode’s independent replay result.

## Proven completion gate

1. Thisacquire_exclusive record replays11/11 required trials and all22 hash-matching originals after native resources retire.
2. Exactly three round receipts and the same nominated HOST/GEO candidate are bound to this mode.
3. Replay does not invent missing native evidence; altered/missing/duplicate data rejects.

## Outputs

1. One independently reviewable result for this exact instance: Post-retirement replay for acquire_exclusive.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. geo01-acquire_exclusive-replay.json
2. geo01-acquire_exclusive-post-retirement-hashes.json
3. geo01-acquire_exclusive-rejection-controls.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T7
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain

## Shared resource locks

1. evidence-replay

**Negative control:** Remove one raw image or substitute another trial’s image within this copied mode bundle; replay rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
