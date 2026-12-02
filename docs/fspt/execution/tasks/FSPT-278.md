# FSPT-278 — Exact installed FSPT claim via acquire_exclusive and rgba_shared_image; requires actual product-route integration and parity before this repetition

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Source and SDK proofs cannot qualify the delivered FSPT package. |
| Phase / milestones | Conditional gateway and native interop / LG6, M7 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-429](FSPT-429.md), [FSPT-265](FSPT-265.md), [FSPT-276](FSPT-276.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Installed FSPT acquire_exclusive/rgba_shared_image route adoption is selected.

## Exact instance

```json
{
  "mode": "acquire_exclusive",
  "transport": "rgba_shared_image",
  "integration_scope": "actual FSPT public route; no mesh/RGBA probe substitution"
}
```

## Inputs

1. Fresh package from FSPT-431; mode-specific source FSPT-260 and FSPT-264 and adopted native FSPT-232 proof for each instance.
2. Execute only this named instance: {"integration_scope": "actual FSPT public route; no mesh/RGBA probe substitution", "mode": "acquire_exclusive", "transport": "rgba_shared_image"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths
2. tools/release/install_local.py
3. tools/release/smoke_test_blender.py
4. tests/acceptance/blender_fspt_async_live_acceptance.py
5. tools/gate/fspt_evidence.py

## Work steps

1. Install the exact frozen package in a fresh private process and verify actual loaded identities for onlyacquire_exclusive/rgba_shared_image.
2. Require this route’s exact source integration/parity/native prerequisites, then execute the required installed public24-state,expanded Live/lifecycle/soak,optical/export controls for this one claim.
3. Retain this route’s original state-linked visuals,launch/lease/process/graphics records and sampled-isolation coverage.
4. Verify successful private uninstall and mode-correct owned cleanup for this one instance; do not run sibling routes.

## Proven completion gate

1. This exactacquire_exclusive/rgba_shared_image installed claim has its own passing positive,negative,functional and public output records.
2. Actual loaded package/native payload and source-mode/transport prerequisites match; SDK/source-only proof cannot fill an installed gap.
3. This bounded functional/route result does not acquire unmeasured joint-performance or other-platform claims.
4. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Exact installed FSPT claim via acquire_exclusive and rgba_shared_image; requires actual product-route integration and parity before this repetition.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-215_acquire_exclusive_rgba_shared_image/installed-route-result.json
2. FSPT-215_acquire_exclusive_rgba_shared_image/loaded-identities.json
3. FSPT-215_acquire_exclusive_rgba_shared_image/originals.json
4. FSPT-215_acquire_exclusive_rgba_shared_image/uninstall-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T9
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. private-installation
4. windows-blender-owned-job

**Negative control:** Substitute a different package,native payload,mode or transport receipt; this installed route binding rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
