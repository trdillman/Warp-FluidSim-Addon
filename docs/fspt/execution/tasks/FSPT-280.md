# FSPT-280 — Actual FSPT source RGBA presentation integration via attach_existing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Probe readback is insufficient for actual viewport resize, color, scheduling and graphics lifetime ownership. |
| Phase / milestones | Conditional gateway and native interop / LG6, M4, M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-274](FSPT-274.md), [FSPT-268](FSPT-268.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (authorization):** Existing route-decision receipt selects FSPT RGBA display via attach_existing.

## Exact instance

```json
{
  "mode": "attach_existing",
  "transport": "rgba_shared_image"
}
```

## Inputs

1. Existing route-decision receipt and qualified mode-specific RGBA probe/API contract; existing pinned-host presentation remains the reference.
2. Execute only this named instance: {"mode": "attach_existing", "transport": "rgba_shared_image"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths
2. fluidSim_warp_blender51/fspt/viewport_backend.py
3. fluidSim_warp_blender51/fspt/viewport.py
4. fluidSim_warp_blender51/blender/fspt_engine.py
5. tests/render/test_fspt_viewport_backend.py
6. tests/acceptance/blender_fspt_viewport_backend_acceptance.py
7. tests/acceptance/blender_fspt_async_viewport_acceptance.py

## Work steps

1. Integrate the frozen supported RGBA native API at the existing presentation backend with explicit route/status identity and supported fallback.
2. Add failing controls for wrong adapter/handle, unsupported image format, nonfinite color, early reuse, resize and delayed old-epoch presentation.
3. Execute actual FSPT render-to-view_draw color/alpha/readback parity, visible motion, resize, camera/light/material edits, multi-view and Final handoff against the pinned-host reference.
4. Exercise delayed CUDA/graphics fences, cancel/device-loss/teardown and retain images/resources until every required completion boundary.
5. Measure complete-path copy/wait/allocation cost and re-open affected frozen performance/installed gates on the new exact product candidate.

## Proven completion gate

1. Actual FSPT RGBA output reaches the viewport with frozen color/alpha/precision and exact completed-image/source identity.
2. No image/display resource is recycled before render and graphics completion; resize/teardown is conclusive and bounded.
3. No admission or mesh receipt replaces image transport proof; explicit baseline fallback remains truthful.
4. New transport adoption does not inherit earlier joint-performance or installed passes; those affected gates are rerun.
5. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual FSPT source RGBA presentation integration via attach_existing.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-217_attach_existing/fspt-shared-image-integration.diff
2. FSPT-217_attach_existing/fspt-shared-image-source-acceptance.json
3. FSPT-217_attach_existing/shared-image-color-raw-originals.json
4. FSPT-217_attach_existing/shared-image-graphics-lifetime-trace.json
5. FSPT-217_attach_existing/affected-qualification-reopen-list.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C13
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Untested assumptions and decision gates

## Shared resource locks

1. external:discovered-controller-or-gateway
2. file:fluidSim_warp_blender51/blender/fspt_engine.py
3. file:fluidSim_warp_blender51/fspt/viewport.py
4. file:fluidSim_warp_blender51/fspt/viewport_backend.py
5. file:tests/acceptance/blender_fspt_async_viewport_acceptance.py
6. file:tests/acceptance/blender_fspt_viewport_backend_acceptance.py
7. file:tests/render/test_fspt_viewport_backend.py
8. fspt-presentation-writer
9. native-gpu-exclusive
10. native:gpu
11. windows-blender-owned-job

**Negative control:** Hold the graphics fence while reusing/resizing the viewport image and switching epochs; the old image remains retained safely and cannot reappear under the new identity.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
