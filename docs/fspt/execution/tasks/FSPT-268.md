# FSPT-268 — Actual RGBA native probe through qualified attach_existing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The complete CUDA-to-graphics path must establish color and safe reuse before adoption. |
| Phase / milestones | Conditional gateway and native interop / M4 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-228](FSPT-228.md), [FSPT-261](FSPT-261.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** RGBA shared-image qualification through attach_existing is selected.

## Exact instance

```json
{
  "mode": "attach_existing"
}
```

## Inputs

1. Reviewed RGBA contract and one qualified selected admission mode; use FSPT-261 instead when attachment is the selected mode.
2. Execute only this named instance: {"mode": "attach_existing"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Implement the smallest disjoint owned native probe using only the frozen supported APIs and pinned target runtime.
2. Execute finite/HDR/color/alpha image upload, draw and independent readback controls; record exact color transform and dimensions.
3. Exercise delayed render/graphics completion, attempted early reuse, resize/reimport, missing support and teardown/device-loss failure paths.
4. Measure copy/wait/ownership costs and reconcile all graphics/native/process resources after the run.

## Proven completion gate

1. Native RGBA draw/readback matches the frozen color/alpha fixture within its reviewed precision bound.
2. Resources cannot be reused/closed before the corresponding render and graphics completion fences.
3. Resize/error/teardown leaves no unowned resources and gives explicit route refusal where unsupported.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual RGBA native probe through qualified attach_existing.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-231_attach_existing/rgba-native-probe.json
2. FSPT-231_attach_existing/rgba-raw-readback-and-screens.json
3. FSPT-231_attach_existing/rgba-fence-allocation-trace.json
4. FSPT-231_attach_existing/rgba-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Task 5
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C13 Presentation and faults

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. sdk-source-writer
4. windows-blender-owned-job

**Negative control:** Delay graphics completion and attempt image reuse, then resize; the old surface stays retained until the fence, with no stale/foreign pixels.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
