# FSPT-428 — Verify all ten demos reopen and execute their claimed features

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | MB — Frontier, medium, high reasoning; faster bounded implementation |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Current ten-demo behavior is a separate acceptance obligation from the four performance scenes. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | REVIEW |
| Required baseline | True |
| Dependencies | [FSPT-426](FSPT-426.md) |
| Advisory effort | [35, 90] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Full gate’s actual saved-demo/playback/effect receipts and current tracked demo inventory.

## Files / inspected seams

1. tools/demos/check_demo_blends.py
2. tools/demos/analyze_demos.py
3. demos/MANIFEST.md
4. demos/buoyancy_ladder.blend
5. demos/capillary_droplet.blend
6. demos/chromatic_vortex.blend
7. demos/crown_splash.blend
8. demos/dam_break.blend
9. demos/deep_plunge.blend
10. demos/nets_showcase.blend
11. demos/paddle_stir.blend
12. demos/viscosity_race.blend
13. demos/water_wheel.blend
14. docs/DEMO_SCENE_CONTRACT.md

## Work steps

1. Check the tracked inventory is exactly the current ten authored demos including nets_showcase, with no example/static fixture promoted to demo.
2. Audit native reopen/reset/frame-handler records for authoritative Domain ownership, correct frame_start, nonempty intended-source solver and visibly changing owned output.
3. Require runtime evidence for each advertised feature, including moving/rigid colliders, viscosity, narrow-band, capillarity, chromatic mixing and Surface Nets.
4. Check the canonical analyzer result and the current paddle_stir focused result according to their real source commands; preserve the four-scene budget inventory separately.

## Proven completion gate

1. Every one of the ten demos passes real reopen/reset/live frame-handler and claimed-feature reachability controls.
2. No saved mesh, temporary external cache, single preload or CPU fixture substitutes for a live demo.
3. The four frozen performance workloads remain unchanged; the historical nine-demo packaging inventory is not reused.

## Outputs

1. all-ten-demo-qualification.json

## Evidence to submit

1. all-ten-demo-qualification.json
2. demo-runtime-feature-map.json
3. demo-original-output-index.json

## Source requirements

1. AGENTS.md — Demo playback contract; exact ten demos
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Regression tests and release enforcement

## Shared resource locks

1. independent-demo-review

**Negative control:** A static saved preview with advancing timeline or a disabled claimed effect cannot satisfy that demo’s receipt.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
