# FSPT-284 — Actual FSPT source native mesh integration/parity via attach_existing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | A fixed-topology SDK mesh proof needs actual product parity and lifetime integration before an FSPT claim. |
| Phase / milestones | Conditional gateway and native interop / LG6, M4, M2 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-277](FSPT-277.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (authorization):** Existing route-decision receipt selects FSPT native mesh via attach_existing.

## Exact instance

```json
{
  "mode": "attach_existing",
  "transport": "vulkan_mesh"
}
```

## Inputs

1. Existing route-decision receipt selecting the supported native mesh route; same-candidate mode-specific HOST/GEO/replay review and frozen producer/capture interfaces.
2. Execute only this named instance: {"mode": "attach_existing", "transport": "vulkan_mesh"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths
2. fluidSim_warp_blender51/blender/fspt_device_bridge.py
3. fluidSim_warp_blender51/blender/fspt_device_runtime.py
4. fluidSim_warp_blender51/blender/fspt_device_scene.py
5. fluidSim_warp_blender51/fspt/device_scene.py
6. fluidSim_warp_blender51/fspt/surface_pool.py
7. tests/acceptance/blender_fspt_device_bridge_acceptance.py
8. tests/acceptance/blender_fspt_device_surface_acceptance.py

## Work steps

1. Bind the existing route decision and reviewed SDK API to the actual publication/capture seam in an isolated source area; preserve established output, solver and playback ownership.
2. Add real-boundary failing controls for unsupported layouts/attributes/modifiers, changed topology/material mapping, wrong adapters and delayed old-route results.
3. Integrate the selected supported transport without assuming positions-only or fixed-topology proof provides required final-surface normals/materials/attributes.
4. Run source contracts and serialized native evaluated-reference parity with Waves/Sheet Detail, translated/reflected/nonuniform transforms, empty/growth/remesh and all producer/reader/graphics lifetime controls.
5. Record new product identity and re-open every affected source/installed/performance gate before any final claim; preserve explicit fallback for unsupported cases.

## Proven completion gate

1. Actual FSPT source uses the selected native route only for qualified eligibility; unsupported capability falls back explicitly or refuses according to the existing contract.
2. Positions meet absolute1e-6m/zero-relative tolerance, topology/material correspondence is exact, normals≤0.1° and required attributes meet1e-5 relative/1e-6 floor.
3. Producer release waits for copy-complete, destination/display resources retain every reader/fence and two total generations include retired storage.
4. A bounded SDK mesh success never substitutes for product optical, installed or total-cost acceptance.
5. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. One independently reviewable result for this exact instance: Actual FSPT source native mesh integration/parity via attach_existing.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-216_attach_existing/fspt-native-mesh-integration.diff
2. FSPT-216_attach_existing/fspt-native-mesh-source-parity.json
3. FSPT-216_attach_existing/native-mesh-event-capacity-trace.json
4. FSPT-216_attach_existing/affected-qualification-reopen-list.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG6
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T8
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C7/C8/C9
4. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization

## Shared resource locks

1. external:discovered-controller-or-gateway
2. file:fluidSim_warp_blender51/blender/fspt_device_bridge.py
3. file:fluidSim_warp_blender51/blender/fspt_device_runtime.py
4. file:fluidSim_warp_blender51/blender/fspt_device_scene.py
5. file:fluidSim_warp_blender51/fspt/device_scene.py
6. file:fluidSim_warp_blender51/fspt/surface_pool.py
7. file:tests/acceptance/blender_fspt_device_bridge_acceptance.py
8. file:tests/acceptance/blender_fspt_device_surface_acceptance.py
9. fspt-device-bridge-writer
10. native-gpu-exclusive
11. native:gpu
12. windows-blender-owned-job

**Negative control:** Present equal-count changed connectivity or a delayed old-route result after modifier invalidation; rebuild/fallback and rejection preserve correct output.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
