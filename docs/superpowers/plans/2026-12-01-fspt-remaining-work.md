# FSPT Remaining Work Implementation Plan

**Reconciled 2 December 2026:** this is the historical package-level plan. Use the [numbered execution catalogue](../../fspt/execution/README.md), [current remote ledger](../../fspt/execution/ledger.json) and [runbook](../../fspt/execution/RUN_TASK.md) for task claims and independent acceptance. The published source checkpoint is now `a8e92f054f3e9202f733e5e3fe8cb110b3665323`; the last audit records 648 planned tasks and no claims, submissions or acceptances. Unchecked historical package steps below are not a second live status ledger. [Current status and source-coverage limits](../../fspt/CURRENT_QUALIFICATION_STATUS.md).

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or superpowers:subagent-driven-development to execute an approved work package. Steps use checkbox syntax. This document plans work; it does not authorize a merge, release, backend switch or a change to the frozen contract.

**Goal:** Complete the remaining FSPT product and qualification work, starting with trustworthy failure evidence and continuously visible Live fluid.

**Architecture:** Continue the existing Blender/Python/Warp CUDA renderer and evaluated-mesh reference, with explicit pinned-host presentation. Complete ordinary GPU-surface routing and persistent resources behind parity/lifetime gates. Lease-gateway and Vulkan work is a separate dependency only for routes that require it; the existing admitted CUDA diagnostic must not wait for it.

**Tech stack:** Certified Blender 5.2.0 LTS, bundled Python 3.13.13 and Warp 1.19.0; re-observe the actual build, driver, GPU, backend, paths and dependency payload on each candidate/platform.

**Spec:** [Frozen acceptance contract](../../fspt/P0_ACCEPTANCE_CONTRACT.md), [bridge design](../../fspt/P2_LIVE_BRIDGE_SPEC.md), [architecture roadmap](https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03), and the [December 1 engineering/qualification tracker](https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863). This repository plan carries forward that tracker's Tasks 0–7 and makes the broader P4/P5 obligations explicit. It does not supersede their requirements or create a second status ledger.

## Baseline and completion boundary

- **P0/M0 is complete**, closed at `1995a7548e632566674a3bda08c7201491a57e5c`: reconciliation, ownership, frozen contract and bounded runtime/API/graphics/OptiX feasibility. [Closure](../../fspt/P0_RECONCILIATION.md). Reopen only evidence invalidated by a relevant runtime/contract change.
- Original 1 December planning baseline: integrated source `f0cf2f32e7247e1910180c85c045e36f8add473f`, including the idle-view lifecycle repair at `848aae4` and merged master/demo changes. Historical evidence head is `0770d2cd752fccac0e3f2e1db1547262975309ca`; last qualified bounded product `c04202628c8729b15a7ae85fbaac8d47aa50a823`. Preserve the existing experimental branch and draft PR 89.
- The planning source was newer than the bounded receipts; the a8e92f05 successor is also unqualified by those installed results: requalify relevant deltas, including `test_fspt_idle_view_lifecycle.py`, simulation admission, Surface Nets/demo and packaging changes. Do not transplant c042026 pass labels onto this integrated source. The current authored demo inventory is ten, including `nets_showcase`; frozen four-scene performance workloads remain unchanged.
- Proof bundles were intentionally removed from the active PR at `7f6a3e3`; keep future raw proofs in owned external archives and reference historical commit/cloud/native manifests. Do not add them back to the PR.
- Verified historical slices: static P1 subset, evaluated Live ownership/image progress, installed optical/async controls, 50 viewport lifecycle cycles, and a separate installed 240-state/600.044252-second functional run. These are not complete P2–P6 exits.
- Open incidents: **FSPT-KEY-001** (earlier installed Live failed after 180 states; rejected key was not retained), visible WAITING at both sampled endpoints of the passing run, and unattributed GPU contamination in the full normal gate. A later pass did not repair or explain either failure.
- Gateway reconciliation: canonical v1 `gpu_lease` acquisition/Job containment was observed. Retained direct-v1 HOST-01 passed 3→0→3 and GEO-01 passed 11/11 on different exact candidates, superseding the earlier not-run/0-of-11 inventory. Same-candidate SDK binding, authenticated v2 acquire/attach, lifecycle/recovery integration and FSPT adoption remain open. Use the tracker's detailed LG evidence table and re-read the actual advertised schema before implementation.
- [Exact installed outcomes](../../fspt/INSTALLED_C042026_20261130.md) and [runtime/full-gate outcomes](../../fspt/RUNTIME_RECOVERY_20261130.md) remain the baseline evidence. No new implementation or test result is claimed by this plan.

## Global constraints

- Existing Simulation Admission, Solver Session, Output Publication, Pending Settings, Playback and Production Bake retain authority. Rendering never steps the solver or changes authored quality. ST-FLIP stays removed.
- One native source writer per owned area; one admitted Windows Blender/GPU job at a time, with private profiles, normal broker routing and mandatory storage hooks. Preserve dirty work, failed trials and owned raw originals.
- Keep publication-age retention (250 ms) separate from authoritative completed-solver-state freshness. Never relabel an old image/state or remove an expiry guard to obtain visibility.
- Bound geometry to two slots including candidate/retired generations; admit optional work before materialization; retain producer storage through copy completion and destination storage through every reader. Failed fences retain ownership.
- Preserve 1920×1080 native profiles, seed 31, Live 1/2/4 spp as independent profiles, Paused 64 spp, Final 1,024 spp, and 12 total scattering events. No hidden adaptation, clamping, upscaling or unqualified history reuse.
- Joint authored-24-Hz Live: ≥24 fresh solved states presented/s; simulated/wall time ≥1; p95/worst state-ready age ≤100/250 ms; D/A wall and p95 step-interval ratios ≤1.05; combined peak VRAM ≤80% of observed physical VRAM. Image quality and interaction limits must also pass.
- Keep source, installed, GUI/GPU, optical, performance and platform results distinct and immutable. A component, model, screenshot or soak cannot replace a missing full gate.
- No new 300-minute execution allocation is assumed. Use bounded work packages with explicit startup, execution and drain budgets; a 600-second soak needs more than a 600-second total reservation.

## Recommended order and dependencies

| Order / work package | Milestone mapping | Completion evidence |
| --- | --- | --- |
| 1. Capture and diagnose failures; establish reliable admission evidence | FSPT-KEY-001, M5/M7; LG0 discovery | Durable rejected/prior keys and named differences; causal diagnosis and regression; observed process ownership and truthful cleanup. |
| 2. Restore continuously visible evaluated Live | M5 / P3 | Correlated draw/eligibility transitions, original temporal screen evidence and changing owned images, with the existing age guard intact. |
| 3. Finish ordinary GPU routing and persistent acceleration | M2/M3 / P2 | Ordinary producer eligibility, evaluated/GPU parity, two-slot lifetime controls, per-asset/refit parity and measured structural cost. |
| Parallel conditional track. Qualify gateway modes and native interop | LG0–LG6 / M4 | Acquire and attach independently qualified; HOST-01 then all GEO-01 trials; RGBA display qualified separately from geometry transport. |
| 4. Complete production appearance and Final optics | P2/P4 | Required material/light/attribute/whitewater coverage, analytic and converged-reference optical/temporal controls, DOF and motion blur. |
| 5. Complete passes, alpha and sequence export | P5 | Ten pass meanings, EXR/PNG color/alpha roundtrips, fresh-process 240-frame sequence and geometry/cache regressions. |
| 6. Satisfy the joint performance/quality contract | M6 / P3/P4 | All fixed/cache/live tiers and presets measured under the frozen paired protocol; unchanged solver budgets and clean admission evidence. |
| 7. Qualify final source and delivered packages | M7 / P6 | Full normal gate, fresh Windows/Linux installed/native checks for claimed routes, independent reviews, original imagery and recoverable delivery. |

The first three packages use the current CUDA/reference route. Gateway source work may proceed independently once its actual repository/owners are identified; it must not consume a simultaneous native GPU run. Optics and export work can use disjoint source areas, but integration follows their interface dependencies. Performance development can measure bottlenecks early; final acceptance waits for the actual required content and route.

## Review focus

1. A report-write or cleanup failure must not erase the original key assertion or make a rejected state accepted — package 1 fault-injection tests.
2. Healthy draw counters with an expired/WAITING visible viewport must not pass continuous-display acceptance — package 2 temporal screen correlation.
3. Coalesced edits, remeshing, equal-count connectivity changes, equal-distance hits and failed refits must not reuse incompatible geometry/material history — package 3 parity and quarantine controls.
4. Lease renewal, attachment or cancellation must not bypass process incarnation, tightened deadlines or GPU/graphics lifetime ownership — gateway adversarial controls.
5. Correct-looking Combined output must not hide missing whitewater, incorrect alpha/pass decomposition or repeated/skipped sequence frames — packages 4–5 independent references/readers.

## Package 1 — Durable diagnostics and causal failure repair

**Files:** modify `tests/acceptance/blender_fspt_live_acceptance.py`, `tests/acceptance/blender_fspt_async_live_acceptance.py`; extend `tests/render/test_fspt_live_acceptance_contract.py`, `test_fspt_async_live_contract.py`, `test_fspt_report_writer.py`. Reuse `blender_fspt_acceptance.write_report(path, report)` and `LiveAcceptance.fail(self)`.

**Interfaces:** preserve `LiveAcceptance.accept_live(self)` and existing four-argument `verify_soak_advance(prior, current, prior_pixels, pixels)` callers. A keyword-only recorder hook may be added without changing the assertion or earlier epoch/progress checks. Compare fixed fields camera digest, width, height, bounce cap and seed; scene-digest-only advancement remains valid.

- [ ] Bind clean product/verifier/package/fixture identities and actual runtime ownership before running. Distinguish a diagnostic reproducing the historical c042026 ZIP from qualification of the newer integrated source. Recover existing admitted controller commands; source discovery, not guessed gateway paths, owns any external tooling changes.
- [ ] Add failing positive/negative tests for scene-only changes, each fixed-field mutation, combined mutations, initial and soak paths, persistent write failure, missing rejected pixels and cleanup failure. Check exact differences and unchanged accepted-state counts.
- [ ] Persist immutable prior/candidate full keys, compared tails, named differences, stage/count, available epoch/generation/frame/revision, geometry/image hashes and matching rejected raw output. Emit a bounded flushed fallback if persistence fails. Recorder exceptions must preserve the original failure outcome.
- [ ] Run `python -m pytest -q tests/render/test_fspt_live_acceptance_contract.py tests/render/test_fspt_async_live_contract.py tests/render/test_fspt_report_writer.py`; expect all applicable controls to pass. Run Windows sharing-semantics cases on Windows.
- [ ] Freeze/review the changed verifier, then run one admitted 240-state, zero-soak diagnostic against the exact baseline ZIP/fixture, 525×298, 25% scale, one sample, six bounces, seed 31, synchronous-reference audit.
- [ ] If reproduced, trace the changed field to the deepest shared owner, add a regression failing before the causal repair, and test a sibling/contrasting route. If not reproduced, retain OPEN status; allow only a trace-supported next probe with a fixed attempt/deadline budget.
- [ ] Investigate full-gate foreign-work attribution using actual PID/creation/parent/job evidence. Keep unknown ownership unknown; external broker changes require its discovered source/owner and independent integration controls. Do not clear contamination or kill unproven processes.

**Completed diagnostic-capture checkpoint:** `bbd154bc` retains the verifier change, passing injection controls and an actual deliberately rejected mismatch receipt; the current tracker records that proof. Reuse the two retained 240-state, zero-soak functional diagnostics within their exact recorded scope. Remaining work includes direct crash attribution, the separate uninstall investigation, native recorder finalization, causal KEY-001 repair and visible-Live evidence. FSPT-KEY-001 remains open; its closure requires a demonstrated mechanism, regression/repair and applicable fresh source/installed acceptance. Follow numbered-task dependencies before starting a new run.

## Package 2 — Continuous visible Live

**Files:** existing `fspt/viewport.py`, `fspt/scheduler.py`, `blender/fspt_engine.py`, `blender/fspt_bridge.py`; shared acceptance writer from package 1. Extend `test_fspt_state_age.py`, `test_fspt_viewport.py`, `test_fspt_bridge.py`, `test_fspt_async_viewport_contract.py` `test_fspt_idle_view_lifecycle.py` and existing native async viewport/Live acceptance.

- [ ] Before deduplication, record CURRENT/RETAINED/WAITING/ERROR transitions, reasons, interval lengths and longest observed gap, including `_pump_view` eligibility. Join the rendered request, completed solver state, accepted image and actual owned-window capture on one declared clock.
- [ ] Reproduce a short visible playback interval and attribute capture/audit/copy/build/trace/collection/upload/draw cost. Keep diagnostic instrumentation cost explicit; compare the declared audit mode rather than silently changing it.
- [ ] Add failing controls for the evidenced bottleneck and stale/mismatched output; implement the smallest scheduling/capture/presentation repair. Preserve nonblocking drawing, the 250 ms eligibility guard and no recurring work without consumers.
- [ ] Regress edits, paused refinement, reset/reopen, resize, multiple views, Final handoff, RNA removal and subscription retirement. Host tests must pass before a serialized native run.
- [ ] Re-run the existing 240-state, 50-cycle and 600-second functional controls on the changed source and exact fresh package. Add original temporal screen evidence showing correctly changing visible fluid throughout the claimed interval; report every measured WAITING gap and incomplete observation interval.

**Exit:** correct displayed imagery and observed eligibility remain consistent; functional progress cannot be certified solely by accepted NPY arrays while representative desktop captures are waiting. Native-1080p quality/throughput remains package 6. Select a canonical fluid image only after visual review; retain Provisional until then.

## Package 3 — Ordinary GPU route and persistent scene resources

**Files:** `blender/fspt_device_bridge.py`, `blender/fspt_device_runtime.py`, `blender/fspt_device_scene.py`, `blender/fspt_scene.py`; `fspt/device_scene.py`, `device_backend.py`, `surface_pool.py`, `viewport_backend.py`, `backend.py`, `async_backend.py`, `contracts.py`, `kernels.py`; coordinate existing `surface_publication.py` / `output_publication.py` / `sim/device_surface.py` owners.

**Interfaces:** retain existing publication/source/epoch identities, `DeviceSceneRequest`, `GeometryArrayBudget`, surface-pool leases and checked Final handoff. Freeze any changed asset/refit interface before its consumers are changed.

- [ ] Add a failing control for ordinary coalesced native/manual edits. Establish an actual exclusive observation boundary, or preserve the latched evaluated fallback; later publication alone cannot clear uncertain eligibility. No extra dependency-graph flush on the solver critical path.
- [ ] Extend existing device-capture/runtime/pool controls and native `blender_fspt_device_surface_acceptance.py`, `blender_fspt_device_bridge_acceptance.py`, `blender_fspt_surface_pool_acceptance.py`, `blender_fspt_viewport_backend_acceptance.py`, `blender_fspt_device_viewport_acceptance.py` for ordinary activation, not just controlled selection.
- [ ] Prove topology/material correspondence exactly; positions within `1e-6 m` absolute and zero relative tolerance, normals within 0.1°, attributes within the frozen `1e-5` relative / `1e-6` absolute floor. Include translated/reflected/nonuniform geometry, Waves/Sheet Detail, modifiers and explicit fallback.
- [ ] Qualify two total generations including retired buffers, admission before materialization, copy-before-producer-retirement, all-reader-before-destination-retirement, failed fences, device loss, disabled consumer and required native output/bake behavior.
- [ ] Preserve the current aggregate/BVH rebuild reference while reproducing per-asset equal-distance winner differences. Add native flat-oracle cases before implementing/refining per-asset traversal/refit. No tolerance or material assignment change to conceal a mismatch.
- [ ] Extend `test_fspt_persistent_assets.py` and `blender_fspt_persistent_assets.py`: unchanged assets, camera/shading-only edits, position refit, equal-count changed connectivity, growth/shrink, instances, removal/empty, failed in-place mutation and unretired readers. Record upload/allocation/build/refit counters and full capacity attribution.

**Exit:** ordinary route and per-asset acceleration each receive their own parity/lifetime result. A verified pool or buffer-reuse optimization does not close either remaining milestone. If tie parity cannot be preserved, retain the correct aggregate path and record the unresolved decision instead of adopting a failing optimization.

## Conditional parallel package — Lease gateway and native interop

**Authority:** existing December 1 tracker Tasks 4–5 and LG-R1–LG-R8 / LG0–LG6 are the detailed contract. Gateway source paths and deployment pins are discovery outputs; they are not FluidSim renderer files.

- [ ] LG0: recover actual Windows tools/list, source/deployment identity, authenticated principals, normalized descriptor schema, v2 receipts and adequate queue/start/execution/drain budgets. Freeze acquire and attach schemas separately before edits.
- [ ] LG1: exactly one normal exclusive acquisition, idempotent principal/launch-ID/digest reconciliation, suspended typed launch, verified PID/creation FILETIME, contained bounded Windows job and exact readiness/listener ownership.
- [ ] LG2: authenticated owner grants, atomic single-use claim, zero acquisitions/no fallback, delegate/epoch/lease/host/GPU/descriptor binding, 256-bit redacted grant and claim expiry ≤60 seconds. Preserve original owner renewal/release authority.
- [ ] LG3: actual isolated broker integration and a real owned inert Windows job. Test duplicate/changed retry, response loss, claim races, post-claim epoch/TTL changes, revoke/cancel/release, spawn/readiness failures, restart/reaper races and uncertain cleanup. Acquisition retires its reservation after drain; attachment settles its work while the owner's lease remains.
- [ ] Enforce the earliest hard lease, current TTL and original session deadline before resume and every dispatch. Tightening may shorten it; renewal cannot extend it. Record sampling coverage/gaps and truthful terminal process/job/listener state.
- [ ] LG4 HOST-01: qualify pinned SDK `0.1.0a4.dev0` / Warp 1.19 / allowed Blender build and matching CUDA/Vulkan adapter, including native 3→0→3 draw/completion/readback and terminal cleanup for each claimed mode.
- [ ] LG5 GEO-01: after the applicable HOST-01, pin the mesh wheel and four helper/verifier hashes; complete all 11 trials, three ownership rounds and 22 raw/PNG artifacts, including replay validation after retirement.
- [ ] LG6: repeat exact FSPT source and installed routes for every newly claimed admission mode. Geometry transport does not qualify RGBA shared-image display; handle types, adapter matching, fences, resize, color and teardown need separate native evidence.

**Exit:** each mode/transport is qualified only for its tested matrix. Current evaluated/CUDA work can progress while attachment or Vulkan is blocked. Runtime reservation, producer-buffer, renderer-reader and graphics-resource ownership are never interchangeable.

## Package 4 — Production appearance and Final optics

**Files:** existing `blender/fspt_scene.py`, `fspt/contracts.py`, `fspt/kernels.py`, `fspt/backend.py`, camera contracts; preserve the authoritative material generators in `blender/materials.py`. Expand `test_fspt_material_translation.py`, `test_fspt_sampling.py`, `test_fspt_camera.py` and native optical fixtures. Split focused optical/material modules only where the accepted interfaces require it.

- [ ] Produce an executable coverage inventory for all ten currently authored demos (including `nets_showcase`) and the required production materials/outputs. Keep unsupported required content explicitly failed until implemented; do not silently hide it or substitute the Glass-only fixture.
- [ ] Build converged same-build Cycles references, independent analytic controls, masks and seed groups before candidate comparison. References start at 4,096 spp, double up to 65,536, and must converge within one quarter of the applicable Final tolerance.
- [ ] Implement/test relevant Principled transmission/roughness, `fluidsim_color` / `fluidsim_viscosity` attributes and fallbacks, textures/mapping/groups/mixes, evaluated shading normals/bump, animation, required visibility and point/particle/whitewater species.
- [ ] Implement/test absorption and required scattering/nested media, rough/opaque liquids, required Blender lights/HDRI/world semantics, shadows/indirect illumination and small-light caustics. Preserve thin interfaces and translated coordinates.
- [ ] Meet the contract's Fresnel ≤0.005, slab ≤0.02, Snell ≤0.25°, TIR ≤0.0001 bounds with required 99% uncertainty controls and ≥1,048,576 stochastic rays. Preserve ordinary/caustic NMAE, thin-feature precision/recall ≥0.95 and temporal disocclusion limits.
- [ ] Implement Final thin-lens DOF and owned time-sampled motion blur using the exact contract fixtures and pixel/energy bounds. Do not interpolate vertex indices across remeshing or step the solver from a render callback.
- [ ] Obtain independent optical and lifecycle/workflow review on immutable outputs; every required rubric dimension must score ≥4/5 with no critical optical defect.

**Exit:** required appearance is implemented and validated, not merely exposed in UI or refused. Introduce backend/sampling/RTX/reconstruction changes only through an explicit measured, equivalent-quality decision; the P0 OptiX triangle is not product qualification.

## Package 5 — Passes, alpha, color and export

**Files:** existing `blender/fspt_engine.py`, backend/image result contracts and release tests; reuse established `blender/cache_bake.py` / playback / export ownership rather than adding solver stepping to the renderer. Extend the existing cache/export regressions and add native FSPT pass/sequence fixtures to the production inventory.

- [ ] Add failing semantic and independently reopened-file tests before implementing each required pass: Combined, Alpha, Depth, Normal, Albedo, Emission, Environment, Direct, Indirect, Transmission.
- [ ] Assert Combined RGB = Emission + Environment + Direct + Indirect; Transmission is an overlapping diagnostic subset, not an extra sum term. Test first-hit normal/albedo/depth semantics and no-hit values.
- [ ] Implement transparent/opaque film, geometric glass coverage, required material alpha/cutouts and antialiasing. Verify 32-bit scene-linear premultiplied EXR and 16-bit display-referred straight-alpha PNG, exactly one color transform, zero alpha, HDR and independent background compositing.
- [ ] Complete a fresh-process 240-frame export with exact names/count/range and source-frame identity, no duplicates/skips, cancel/resume, failed-output refusal and owned cleanup. Regress geometry/cache/VDB/Alembic/USD workflows applicable to the change.

**Exit:** independent readers and exact-frame controls pass on source and installed candidates; synthetic P0 pass buffers and single opaque Combined files are not substitutes.

## Package 6 — Joint performance and quality qualification

**Files/runners:** retain `tools/gate/fspt_contract.py`, `tools/performance_budget.py`, `tools/benchmark_versions.py`, `tools/run_production_gate.py` and their existing truthfulness/contract tests. Add only the missing frozen workload/measurement adapters, with source/fixture hashes and meaningful rejection controls.

- [ ] Freeze generators, geometry, cameras, settings and masks for FIXED / ANIMATED_CACHE / LIVE, fixed 250k/1M/4M triangle tiers and Live 100k/500k/1M particle tiers. Initial populations are within 5% of named tiers; unavailable rows stay explicitly Blocked/Failed/Not run.
- [ ] Measure A (renderer disabled), B (matched extra surface demand), C (bridge/acceleration) and D (render/display), using A-B-C-D, D-C-B-A, A-B-C-D, D-C-B-A; 120 warmup plus ≥600 measured states/images per lane and a separate ≥600-second same-profile Live soak.
- [ ] Evaluate all frozen 1080p Live/Paused/Final presets with actual completed-state clocks, independent image/reference/mask evidence, memory including scratch/replacement/retired/display/history, and real interaction latency. Qualify the actual adaptive scheduler separately from matched-demand attribution.
- [ ] Apply all joint limits in Global Constraints and the exact remaining contract requirements. The separate 1M-triangle fixed target is ≥30 new traced images/s and p95 interval ≤33⅓ ms; report 60 images/s separately, never as live solver throughput.
- [ ] Preserve the existing release 4.0.1 comparison, eight-trial ABBA/BAAB protocol, guarded early stop, frames 1–48, accuracy and owned exceptions. Reject contamination, mismatched provenance and incomplete raw trials.
- [ ] For a failed target, retain stage attribution and define one bounded evidence-led repair. If the contract cannot be met, report the measured constraint and concrete options without silently lowering quality or thresholds.

**Exit:** image quality, fresh visible throughput, solver interference, latency and memory pass together for every claimed route/profile. Early profiling is useful evidence but does not mark this package complete.

## Package 7 — Final source, packages, platforms and delivery

- [ ] Freeze the actual final product and verifier; bind independently reviewed distribution/runtime provenance and original failed history. Reuse only immutable receipts whose exact scope/inputs remain valid.
- [ ] Run `python tools/run_production_gate.py --include-gui --measure-budget` through normal owned admission with storage hooks. Expect the exact full-pass manifest/terminal result and clean sampled terminal lease; no stitching of child markers.
- [ ] Build with the existing canonical extension builder. Freshly install, verify loaded Python/native payloads, run every claimed public GUI/GPU/optical/export route and verify uninstall. Keep Windows and native installed Linux results separate; Linux archive inspection is not runtime qualification.
- [ ] Have both independent reviewers inspect the same immutable candidate and originals; disposition findings and re-run affected gates. Include original Live/Paused/Final images, temporal captures, raw/reference arrays, commands and performance receipts. Select the canonical image from qualified real fluid.
- [ ] Update the existing M/LG tracker and draft PR, retain source/native proof, and confirm a restorable off-machine checkpoint. The November 30 native binary ZIP has only a verified local Dropbox-folder copy; cloud sync remains unconfirmed until independently established.

**Exit:** claimed technical scope is fully qualified with no mandatory missing result or unresolved required defect. Tyler's primary-branch integration/release decision is separate.

## Execution and reporting

Execute one reviewable work package at a time. The recommended first session targets package 1's durable mismatch record and package 2's short display attribution capture, not a promise to complete this whole roadmap in a single allocation. Each later independent subsystem receives its own bounded executable subplan before code; gateway file paths cannot be filled in by guesswork.

Report after each checkpoint: exact change, test/runtime result, visual result, remaining limit and next gate. Preserve the distinction between diagnostic capture, incident repair, bounded functional acceptance and full product qualification. This plan was self-checked against the P0 contract, December 1 tracker and current repository owners; implementation and native validation are intentionally not started by the planning task.
