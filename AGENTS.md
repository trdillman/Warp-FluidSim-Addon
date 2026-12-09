# AGENTS.md

## Active local development workflow

From the repository root, the production command is
`python tools/run_production_gate.py`. Run one gate at a time: make sure no
other session is using the GPU (or, with `--include-gui`, Blender windows).
The command runs the mandatory storage regressions and pre-production/end-task
storage reports itself; no external wrapper is required. Follow the storage
task-start/ownership/retention/cleanup procedure in `docs/RELEASING.md`, and
never disable the hook for ordinary development runs. Storage checks alone do
not qualify a release candidate.

Build the Blender 5.2 FluidSim Warp add-on from the in-repo requirements. Keep simulation GPU-resident, support interactive viewport playback, and preserve the listed FluidSim features. The original porting contracts (enums, kernel inventory, dispatch/custom-kernel contracts, UI behavior, profiling, validation targets) were removed from the tree and live in git history. The live field-storage contract is a sparse tiled leaf grid: fixed 8x8x8 leaf tiles addressed through a flat leaf table, without hierarchical tree storage.

## Experiment scope decision — 1 November 2026

The owner permanently removed ST-FLIP (Spatiotemporal FLIP / Variable
Projection) from FluidSim's global project scope. Its solver, settings and UI
were removed in 3.0. Do not implement, schedule, merge or reactivate ST-FLIP.
Keep historical tags, changelogs, migration notes, evidence and legacy-schema
comparison support as records, not revival candidates. Ordinary FLIP/APIC
remains in scope.

The owner reactivated native GPU interop (`codex/native-gpu-interop*`) and
particle-surface rendering APIs
(`claude/particle-surface-rendering-apis-f62356`) for recovered-source review
and a new implementation and validation plan. Recover the actual experimental
sources first, work in clean isolated branches based on fresh `origin/master`,
then qualify dependencies and runtime behavior with current tests and evidence
before proposing reviewable PRs. Dependency/runtime qualification remains open;
historical results do not establish current acceptance. This does not authorize
merge or release.

## Architecture ownership

- `blender/simulation_admission.py` owns coherent Admission Snapshot capture, preflight, Replacement Cutover, solver configuration, and admission cleanup.
- `blender/scene_bridge.py` owns only the Solver Session, direct scene synchronization/stepping, statistics, errors, teardown, and established lifecycle compatibility functions.
- `blender/output_publication.py` owns persistent output preparation/publication; `viewport_overlay.py` draws diagnostics only.
- `blender/playback.py` owns non-authoritative Preview/Cache Playback policy and playback handlers. Preserve its exact catch-up, desynchronization, status, error, and backend presentation.
- `blender/cache_bake.py` owns sequential Production Cache Bake. It bypasses Preview Playback handlers and Output Publication and writes full authoritative cache data. Since `d2a6b6d` the `dam_break` and `crown_splash` bakes are bitwise repeatable on the same GPU and Warp version (the PCG dot product, P2G binning, shape emission and whitewater recycling are ordered). Do not generalise that claim: mesh and compiled-source emitters, color mixing, the `kernels_core` splat and pressure `leaf_rhs` still use arrival-order cursors or float atomics, marching-cubes output is unverified, and results change across GPUs and Warp versions.
- `blender/pending_settings.py` owns the exhaustive setting lifecycle registry, Applied Settings Snapshots, pending presentation/transitions, and depsgraph/undo/load handlers. UI/property adapters must not reconstruct this policy.
- Dependency direction is adapters → deep Blender modules → Solver Settings / Output Publication / Solver Session → `sim` and `io`. Review artifacts do not certify core behavior without source/runtime evidence.

## Diagnosis scope contract

- Treat the named demo, scene, test, report, or lower-agent finding as the reproducer, not as presumed ownership of the defect. Before claiming a root cause, trace the observed path to the deepest shared owner and enumerate its production callers and sibling lanes.
- Every diagnosis must classify scope as one-off, shared-path, or unproven. A one-off claim requires evidence that the reproducer is unique and the shared path is unaffected. A shared-path claim must name affected lanes and activation conditions. Without caller tracing and a sibling or contrasting-path check, report the diagnosis as unproven.
- Do not attribute an architectural defect to the demo that exposed it. Apply this rule equally to problems reported by the Owner, users, tests, reviewers, or lower agents.
- Passing one reproducer does not close a shared-path issue. Verify the common seam and at least one affected sibling lane before claiming resolution.

## Demo playback contract

- `docs/DEMO_SCENE_CONTRACT.md` is the canonical definition of a demo. Reserve **demo** for a real, reopenable FluidSim simulation; static examples, renders, fixtures, benchmarks, and review scenes are not demos.
- Every tracked `demos/*.blend` is a playable demo, including source-workflow, cache-review, and opt-in scenes. It must contain a designated Domain object with authoritative object-owned settings, reopen at `frame_start` with live playback ready, restart from that frame, initialize a non-empty solver through its intended owned sources or seed objects, and publish visibly changing owned particle, whitewater, or surface output when advanced by the real frame handlers.
- The feature named by a demo must execute in the production runtime, not merely appear in UI state, labels, metadata, or precomputed geometry. A Custom Effects demo must have an enabled, applied scene effect, a real domain and non-empty solver, runtime effect execution during frame advancement, and dispatch/call evidence or a deterministic output difference from a disabled-effect control.
- A saved preview mesh, static before/after comparison, build-time-only solver state, external temporary cache, single preloaded frame, or generated CPU fixture does not satisfy the demo contract. Demo builders must leave no hidden foreign seed objects, stale Scene mirrors, or settings from another demo.
- Files under `fluidSim_warp_blender51/resources/examples/` are examples or validation artifacts unless separately promoted through the complete demo contract. Never open or present one as fulfillment of a demo request solely because it is a `.blend` file or contains effect-generated geometry.
- `tools/demos/check_demo_blends.py` is the executable all-demo gate. Keep its tracked scene inventory and owned-source/seed expectations synchronized with `demos/*.blend`; verify authoritative domain ownership, reset/reopen initialization, nonzero solver state, and changing owned output through the real frame path. Add focused runtime acceptance for the capability each new demo claims.

## Verified workflows

- For background demo builds/checks, always add `--factory-startup`, including older abbreviated commands below. This prevents installed startup add-ons and stale handlers from contaminating source-owned acceptance. It does not save preferences, but it is not profile-safe on its own: Blender then treats every installed extension as disabled, and its wheel sync deletes their wheels (Warp included) from the regular profile's `extensions/.local`. So every manual `--factory-startup` command below must also set `BLENDER_USER_EXTENSIONS` to a private absolute directory, such as `<repo>/artifacts/gate_blender_user_extensions`; `tools/run_production_gate.py` sets this itself. If a run went without it, start Blender normally or run `python tools/release/install_local.py --blender <exe> --probe-only --install-warp` with `PYTHONPATH` unset to restore the wheels. GUI work still uses the canonical isolated Blender MCP launcher.

- From the repo root, run `python tools/run_production_gate.py` for the default headless gate; add `--include-gui` (or set `FLUIDSIM_FULL_GUI_ACCEPTANCE=1`) for the full production gate, including interactive GUI acceptance and saved-demo timeline playback/report validation.
- There is no policy-drift report or validator (removed 2026-09-25). Do not recreate `POLICY_DRIFT_REPORT.md`, `tools/validate_policy_drift_reports.py`, or `TASK-POLICY-DRIFT-*` cards, and do not re-run the gate or commit report/evidence refreshes just because `master` moved. Run the production gate only when a change can affect simulation output, GUI, or packaging; `artifacts/production_gate_manifest.json` is that run's evidence.
- To isolate the GUI lane, run `blender --factory-startup --python tests/acceptance/blender_gui_acceptance.py`; validate a generated saved-demo playback report with `python tools/gate/validate_gui_playback_report.py artifacts/gui_playback_probe.json`. These are non-background checks; the full gate wires the playback probe to `demos/dam_break.blend`.
- To run the saved-demo playback probe directly, set `FLUIDSIM_PLAYBACK_BLEND=demos/dam_break.blend` and `FLUIDSIM_PLAYBACK_REPORT=artifacts/gui_playback_probe.json`, then run `blender --factory-startup --python tests/acceptance/blender_gui_playback_probe.py`; validate the report with `python tools/gate/validate_gui_playback_report.py artifacts/gui_playback_probe.json`.
- For interactive playback performance changes, run `FLUIDSIM_USER_PATH_PROFILE=1 python tools/run_production_gate.py` or the focused `blender --background --factory-startup --python tools/profiling/profile_user_path.py -- --frames 6 --voxel-size 0.08 --max-particles 200000 --collider-subdiv 2 --json-out artifacts/user_path_profile.json` profile.
- Run the full Python regression suite with `python -m pytest -q`; use the production gate for Blender/CUDA/runtime changes because it invokes Blender 5.2's bundled Python and acceptance lanes.
- For deep-module refactor or ownership changes, run `python -m pytest -q tests/sources/test_sourcing_pipeline.py tests/sources/test_mesh_source_pipeline.py tests/solver/test_pressure_projection_regressions.py tests/runtime/test_memory_safety_recovery.py tests/perf/test_performance_hotpath_contracts.py` for the focused non-Blender contract lane.
- For source-array schema, benchmark, cache-ownership, or pending-action changes, run `python -m pytest -q tests/runtime/test_addon_core_regressions.py tests/perf/test_benchmark_validation.py tests/ui/test_operator_panel_behavior.py tests/ui/test_phase4_pending_interaction.py tests/sources/test_point_source_pipeline.py tests/runtime/test_scene_bridge_cache_playback.py tests/sources/test_source_region_compilation.py`.
- For cache/live playback, sparse leaf-grid, production-gate truthfulness, or active-viscosity changes, run `python -m pytest -q tests/cache_io/test_frame_output.py tests/runtime/test_scene_bridge_cache_playback.py tests/gate/test_production_gate_truthfulness.py tests/solver/test_sparse_leaf_grid_contract.py tests/solver/test_viscosity_active_work_regressions.py`.
- For force-field or source-emission lifecycle changes, run `python -m pytest -q tests/solver/test_force_subsystem_contracts.py tests/sources/test_source_field_force_contract.py tests/sources/test_source_emission_lifecycle.py` and `blender --background --factory-startup --python tests/acceptance/blender_force_region_acceptance.py`; expect `FORCE-REGION-ACCEPTANCE-PASS`. Analytic objects with role **Force** act in the solver forces phase after P2G and must not source liquid.
- For source-capacity planning or transactional emission changes, also run `blender --background --factory-startup --python tests/acceptance/blender_capacity_planner_acceptance.py -- --json-out artifacts/capacity_planner_acceptance.json`; expect `CAPACITY-PLANNER-ACCEPTANCE-PASS` and its report.
- For Phase 2 source capability acceptance, run each of `tests/acceptance/blender_source_lifecycle_acceptance.py`, `tests/acceptance/blender_source_region_acceptance.py`, `tests/acceptance/blender_animated_source_acceptance.py`, `tests/acceptance/blender_point_source_acceptance.py`, and `tests/acceptance/blender_volume_source_acceptance.py` as `blender --background --factory-startup --python tests/blender_<capability>_acceptance.py -- --json-out artifacts/source_acceptance/<capability>.json`; validate each report with `python tools/gate/validate_source_acceptance_report.py artifacts/source_acceptance/<capability>.json` and expect the matching `*-SOURCE-ACCEPTANCE-PASS` plus `SOURCE-ACCEPTANCE-REPORT-PASS` markers.
- For Phase 3 source UI/schema and role-separation changes, run `blender --background --factory-startup --python tests/acceptance/blender_phase3_source_ui_acceptance.py -- --json-out artifacts/phase3_source_ui_acceptance.json` and expect `PHASE3-SOURCE-UI-ACCEPTANCE-PASS`.
- For domain data-model changes (`obj.fluidsim_domain`, `active_domain_settings`, or the pre-1.1 file check in `blender/file_compat.py`), run `python -m pytest -q tests/ui/test_file_compat.py tests/runtime/test_scene_bridge_settings.py tests/runtime/test_scene_bridge_collider_cache.py` and `blender --background --factory-startup --python tests/acceptance/blender_pre_bridge_file_acceptance.py`; expect `PRE-BRIDGE-FILE-ACCEPTANCE-PASS`. 2.0 opens files saved by FluidSim 1.1 or later; it does not migrate older files, it flags them (a scene group that stores domain-only settings without the 1.1 `schema_version = 1` stamp) and tells the user to re-save in 1.1. Domain solver settings and the height-profile image belong to `obj.fluidsim_domain`; the live flag and surface material remain Scene-owned. A demo `.blend` must never be flagged (`tools/demos/check_demo_blends.py` refuses one). Ordinary runtime fixtures must designate a Domain and author solver fields through `active_domain_settings(scene)`, retaining only presentation/status controls on `scene.fluidsim`.
- For the profile-safe Phase 3 visible review, run `python tools/gate/launch_profile_safe_addon_review.py --blend demos/dam_break.blend --report artifacts/profile_safe_final_source_review.json --review-script tests/acceptance/blender_phase3_profile_safe_review.py` and expect `FLUIDSIM-PROFILE-SAFE-REVIEW-PASS`; the launcher uses a temporary add-on copy and verifies owned-process cleanup plus unchanged Blender profile hashes.
- For source-compiler performance changes, run `blender --background --factory-startup --python tools/profiling/profile_source_pipeline.py -- --frames 30 --json-out artifacts/source_pipeline_profile.json`; expect `SOURCE-PIPELINE-PROFILE-PASS`. Use Blender's bundled Python for this workflow because system Python lacks the bundled OpenVDB dependency.
- For collider/mesh-source gather, evaluated-mesh caching, or watertight-validation changes, run `python -m pytest -q tests/runtime/test_scene_bridge_collider_cache.py` and `blender --background --factory-startup --python tests/acceptance/blender_mesh_source_acceptance.py`. Watertight edge analysis is deferred to SOLID mesh sinks only and must never run on the collider/source gather path; `test_watertight_check_is_deferred_to_solid_sink_consumers` enforces that.
- For Pending Settings ownership or interaction changes, run `python -m pytest -q tests/runtime/test_pending_settings_registry.py tests/ui/test_phase4_pending_interaction.py tests/ui/test_operator_panel_behavior.py`, `blender --background --factory-startup --python tests/acceptance/blender_phase4_live_interaction_acceptance.py`, and the handler persistence gate.
- For GPU liquid color-mixing or chromatic-vortex changes, run `python -m pytest -q tests/solver/test_color_mixing.py tests/runtime/test_pending_settings_registry.py tests/runtime/test_solver_settings_projection.py`, then `blender --background --factory-startup --python tests/acceptance/blender_color_mixing_runtime_acceptance.py` and `blender --background --factory-startup --python tests/acceptance/blender_color_mixing_ui_acceptance.py`; expect `COLOR-MIXING-RUNTIME-ACCEPTANCE-PASS` and `COLOR-MIXING-UI-ACCEPTANCE-PASS`.
- For app-handler registration changes, run `blender --background --factory-startup --python tests/acceptance/blender_handler_persistence_gate.py`. That gate checks every add-on handler list, asserts each callback carries `@persistent`, and asserts none are dropped across a save/reopen cycle; add new handler lists to its `HANDLER_LISTS` when registering into them.
- For GPU solver timing changes, run `"C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" tools/profiling/profile_gpu_solver.py --device cuda:0 --frames 8 --warmup 2 --json-out artifacts/gpu_solver_profile.json`.
- For Simulation Admission ownership or cutover changes, run `python -m pytest -q tests/runtime/test_scene_bridge_capacity_initialization.py tests/runtime/test_capacity_planner.py tests/runtime/test_memory_safety_recovery.py tests/sources/test_sourcing_pipeline.py tests/sources/test_source_emission_lifecycle.py tests/solver/test_particle_capacity_growth.py tests/runtime/test_solver_settings_projection.py tests/ui/test_simulation_admission.py` and `blender --background --factory-startup --python tests/acceptance/blender_simulation_admission_acceptance.py`; expect `SIMULATION-ADMISSION-ACCEPTANCE-PASS`.
- For standalone runtime regression checks, run `blender --background --factory-startup --python tests/acceptance/blender_cache_export_pipeline.py`, `blender --background --factory-startup --python tests/acceptance/blender_memory_safety_gate.py`, `blender --background --factory-startup --python tests/acceptance/blender_handler_persistence_gate.py`, and `blender --background --factory-startup --python tests/acceptance/blender_viewport_2frame_gate.py`. For full background add-on acceptance and viewport attribute visualization, also run `blender --background --factory-startup --python tests/acceptance/blender_background_acceptance.py` and `blender --background --factory-startup --python tests/acceptance/blender_attribute_viz_acceptance.py`.
- For evaluated mesh source/sink acceptance, run `blender --background --factory-startup --python tests/acceptance/blender_mesh_source_acceptance.py` and expect `MESH-SOURCE-ACCEPTANCE-PASS`; this verifies modifier-evaluated triangle emission, live solver advancement, and watertight Solid sink rejection without fallback.
- For focused surface validation, run `blender --background --factory-startup --python tests/scripts/headless_surface_resolution_pipeline.py -- --device cuda:0`.
- For decoupled surface-resolution acceptance, run `blender --background --factory-startup --python tests/scripts/headless_surface_resolution_pipeline.py -- --device cuda:0 --particles 500000 --frames 24`.
- The project has exactly ten demos: `dam_break`, `crown_splash`, `paddle_stir`, `chromatic_vortex`, the two rigid-coupling (Dynamic collider) demos `buoyancy_ladder` and `water_wheel`, and the three feature demos `viscosity_race` (per-source viscosity), `deep_plunge` (narrow-band particles) `capillary_droplet` (zero-g surface tension) and `nets_showcase` (the 2 mm Surface Nets draft; the 1 mm hero is built untracked into `artifacts/review_demos/`). `demos/` holds only these, and `tools/demos/check_demo_blends.py` fails if any other `.blend` appears there. Build demos with `blender --background --python tools/demos/build_demo_scenes.py`; use `-- --list-scenes`, `-- --standard-cache-scenes`, or `-- dam_break crown_splash paddle_stir buoyancy_ladder water_wheel viscosity_race deep_plunge capillary_droplet` to select targets (`nets_showcase` ships only with `NETS_SHOWCASE_SHIP=1 NETS_SHOWCASE_PRESET=draft`). The performance budget and benchmarks cover only the first four. `chromatic_vortex` has no builder: it is a saved scene, and the color-mixing acceptance tests open it too.
- `dam_break` is a rocky cove: its mesh colliders (dam abutments, cove terrain, sea stack, jetty), the visual training walls and apron, the reservoir and the domain all come from `tools/demos/dam_break_cove.py`, which the builder, `analyze_demos.py` and `check_demo_blends.py` share.
- Verify saved demo files with `blender --background --python tools/demos/check_demo_blends.py`, then analyze outputs with `python tools/demos/analyze_demos.py` and expect `DEMO-ANALYSIS-PASS (21/21)`. `tools/demos/analyze_demos.py` parses `sys.argv` directly, so run it under plain `python`, never through `blender --background --python`.
- For moving-collider (rotating/translating obstacle) changes, build and analyze `paddle_stir`: `blender --background --python tools/demos/build_demo_scenes.py -- paddle_stir`, then `python tools/demos/analyze_demos.py paddle_stir`. It is opt-in and outside the canonical 21/21 set, so the bare analyzer run is unaffected. The current rebuilt demo is expected to report `DEMO-ANALYSIS-PASS (10/10)`; treat any failing check as a regression.


## Unreleased post-3.0 review candidate

The Append/VDB implementation and evidence boundary are in `docs/POST_3_0_VERIFICATION.md`. Read it before merging or qualifying this candidate. New baked SDF origin metadata is optional within cache v3; do not invent an origin for legacy caches. Jacobi work in this task is diagnosis only: the single-check experiment is not a production repair or permission to change simulation defaults. The published release and its qualification record remain unchanged.

<!-- blender-delivery-kit:start -->
## Blender Delivery Kit

This project has a private Blender Delivery Kit collection under `.agents/skills/`
and portable tooling under `.blender-delivery/`. For Blender add-on specification,
implementation, omission review, tutorials, runtime verification or delivery,
read `.agents/skills/bdk-delivery/SKILL.md` and apply its relevant collection.
Run `python .blender-delivery/bin/bdk.py collections` to discover installed domain
collections and references. Preserve the owner's task scope and explicit holds.
Agents own requirement discovery, complete public journeys, tutorial execution,
shared state and installed-runtime evidence. Existing user instructions win.
<!-- blender-delivery-kit:end -->
