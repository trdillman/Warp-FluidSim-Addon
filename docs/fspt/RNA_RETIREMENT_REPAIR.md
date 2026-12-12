# Retire FSPT views after Blender removes engine RNA

The `88e7995` bounded-audit native run completed its 240-state prefix and
600.0275-second soak (3,862 new states, 3,861 changed images), then failed its
mandatory final empty-arbiter assertion. The original terminal also reports
`StructRNA of type FSPTRenderEngine has been removed` during backend teardown.
Its overall result remains FAILED. Raw evidence is retained under
`E:/Codex/FluidSim-FSPT-20261130/audit-worker-88e7995-focused/`.

## Shared ownership defect and repair

The engine's native Blender wrapper and the independent `ViewportState` have
different lifetimes. If invalid RNA prevents `engine.close()` from reaching
its Python view, the previous lifecycle retry considered only views whose
earlier close had already failed. A pending independent view could therefore
keep its active device lease without entering that retry set.

`_retire_failed_views` now visits every remaining coordinator view plus
strongly retained failures at its existing explicit lifecycle boundaries.
Removed-RNA wrappers are skipped when finding an engine owner; an independent
view closes directly when its wrapper is unavailable. A still-valid engine
finishes its enclosing cleanup. CUDA retirement failures still retain the
view/backend and active ownership for a checked retry.

Scope is **shared-path**: history (load/undo/redo) and unregister use this
helper. Final's request-preserving retirement path is unchanged. This source
defect matches the native teardown symptom. The exact `0f70fc4` rerun passed
terminal arbiter retirement, but raw logs still contained CPU callback and
destructor RNA errors. The subsequent
[subscription repair](RNA_SUBSCRIPTION_RETIREMENT.md) addresses that lifetime
seam separately. Its bounded native progress and 50-cycle cleanup-ledger
results are recorded in the [current continuation](SESSION_20261130_CONTINUATION.md).
The earlier synchronous soak's root cause and the full performance contract
are not established by this lifecycle repair.

## Controls

Four added cases reproduce removed RNA with an active pending device lease
and queued capture/backend intents, across history and unregister. Both
successful retirement and failed-then-recovered retirement are checked. All
four failed before the repair, then passed. Existing healthy-engine and orphan
recovery controls remain intact.

- Orphan lifecycle: 10 passed.
- Renderer/gate: 818 passed, 41 runtime-dependent skips.
- Explicit Linux CPU host: 4,688 passed, 66 skipped, 377 CUDA/Blender
  deselected; four warnings; 220.63 seconds.
- Independent review: no actionable P1/P2; 57 boundary/Final/lifecycle tests
  passed in the reviewer's run.
- Product/test Ruff and whitespace: passed.

## Native qualification constraints

The unchanged normal production command on `88e7995` obtained a clean sampled
exclusive lease, then stopped with 49 CUDA-regression failures (35 tests in
that batch passed). NVRTC reported `No space left on device` while writing a
precompiled header in its C: private temporary profile, followed by kernel
build error 6. This is retained as a failed gate, without a physics-regression
or production-pass inference. The remaining mandatory lanes did not finish.

The failed run's owned controller profile was moved to
`E:/Codex/FluidSim-FSPT-20261130/failed-production-88e7995-profile`; all 35
file hashes matched before/after. The source and destination are recorded in
the adjacent `.move.json` receipt. Existing unrelated files were preserved.

C: remains nearly full. Subsequent qualification uses a short detached E:
checkout of the exact reviewed successor and private E: profiles/temp/cache,
with the existing normal gate command, storage hooks, runtime pins and
acceptance thresholds. The active C: development checkout remains preserved.
