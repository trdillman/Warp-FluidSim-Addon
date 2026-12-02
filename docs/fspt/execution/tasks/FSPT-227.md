# FSPT-227 — Bind exact GEO-01 eleven-trial inventory and helper hashes

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | OR — Open-weight, economical, low-to-medium reasoning; latency tolerant |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Deterministic manifest recovery is narrow work after candidate nomination. |
| Phase / milestones | Conditional gateway and native interop / LG5 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-224](FSPT-224.md) |
| Advisory effort | [20, 45] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Vulkan mesh transport qualification is selected.

## Inputs

1. Recovered GEO procedure, mesh wheel and actual helper/verifier files.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Recover exact eleven trial names/assertions and ownership-round mapping from the existing procedure; do not invent missing trial definitions.
2. Record full mesh-wheel SHA-256 and all four helper/verifier hashes on the nominated candidate.
3. Assign one immutable receipt and raw/PNG pair to each trial, with three ownership rounds and terminal replay inputs.
4. Verify HOST and GEO prerequisite pins match for each selected mode before dispatch.

## Proven completion gate

1. Exactly 11 distinct required trials, 3 ownership rounds and 22 raw/PNG output slots are enumerated.
2. All four helper/verifier hashes and the wheel hash are full exact values, not truncated historical labels.
3. Any missing recovered trial definition blocks GEO dispatch.

## Outputs

1. geo01-trial-manifest.json

## Evidence to submit

1. geo01-trial-manifest.json
2. geo01-pin-parity.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain

## Shared resource locks

1. sdk-source-read

**Negative control:** Duplicate one trial ID or change one helper hash in a manifest copy; validation rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
