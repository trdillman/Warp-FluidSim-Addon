# FSPT-266 — Run all GEO-01 trials via attach_existing on the HOST candidate

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Mesh scenario acceptance must use the exact accepted HOST stack and mode. |
| Phase / milestones | Conditional gateway and native interop / LG5 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-261](FSPT-261.md), [FSPT-227](FSPT-227.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Vulkan mesh transport via attach_existing is selected.

## Inputs

1. Accepted mode-specific HOST receipt and frozen eleven-trial manifest.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Verify identical source/wheel/runtime/adapter/schema/helper/verifier pins against the accepted HOST receipt before execution.
2. Run the exact eleven recovered GEO trials across the three declared ownership rounds through serialized owned jobs.
3. Save the raw result and PNG original for every trial with state/resource identity and full hashes.
4. Collect mode-correct process/job/listener/lease terminal records for every ownership round and preserve every failure.

## Proven completion gate

1. 11/11 unique required trials pass on the same nominated HOST candidate and mode.
2. All 22 raw/PNG originals exist and match their retained hashes.
3. All 3 ownership rounds have conclusive correlated terminal receipts; no source/wheel substitution occurred.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. geo01-attach_existing-results.json

## Evidence to submit

1. geo01-attach_existing-results.json
2. geo01-attach_existing-22-originals.json
3. geo01-attach_existing-three-round-terminals.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T8
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. windows-blender-owned-job

**Negative control:** Use the recovered GEO invalid mesh/device/lifetime cases and demonstrate the intended refusal; missing/duplicate trial output prevents a pass.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
