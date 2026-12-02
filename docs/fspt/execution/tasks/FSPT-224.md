# FSPT-224 — Nominate one SDK/mesh candidate and native prerequisite manifest

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Different historical HOST/GEO binaries cannot establish one combined candidate. |
| Phase / milestones | Conditional gateway and native interop / LG4, LG5 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-214](FSPT-214.md), [FSPT-221](FSPT-221.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [30, 70] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Native SDK/Vulkan/mesh route qualification is selected.

## Inputs

1. Historical HOST fa1936a4/wheel 97eb4d4a… and GEO 7babb4dd/wheel d1e8ee6e…; discovered full hashes.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Recover full historical hashes and original scope without rerunning bounded trials solely to refresh inventory.
2. Nominate the actual same source/SDK wheel for new HOST and GEO claims and bind private SDK 0.1.0a4.dev0, Warp 1.19 and allowed Blender build.
3. Bind loaded executable/Python/native-library paths, matching CUDA/Vulkan adapter identifiers, observer and verifier identities.
4. Freeze supported HOST/GEO commands, process/profile ownership and adequate budgets for each selected mode.

## Proven completion gate

1. The nominated new HOST/GEO run inputs share the exact declared candidate and dependency pins.
2. Matching CUDA/Vulkan adapter is observed from identifiers, not inferred from a display name.
3. No Blender/Python/Warp upgrade or incompatible cp312 dependency is silently introduced.

## Outputs

1. native-interop-candidate.json

## Evidence to submit

1. native-interop-candidate.json
2. full-historical-hash-index.json
3. native-budget-manifest.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG4
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG5
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Evidence status and qualification boundary

## Shared resource locks

1. sdk-source-read

**Negative control:** Compare differing wheel/build or adapter identifiers; preflight blocks a combined qualification claim.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
