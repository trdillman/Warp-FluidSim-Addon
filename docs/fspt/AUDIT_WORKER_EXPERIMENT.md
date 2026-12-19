# Independent geometry audit experiment — 30 November 2026

**Overall native result at `88e7995`: FAILED at final retirement.** The
240-state prefix and 600.027539-second soak completed (3,862 additional states,
3,861 changed images), then the required empty-arbiter assertion failed after
an engine RNA removal error. The lease `89f8e840fd50` was released clean with
611 GPU samples, no contamination and child exit 1. Successful image progress
does not waive failed teardown. [Shared lifecycle repair](RNA_RETIREMENT_REPAIR.md)
is committed separately at `0f70fc4`. Its exact rerun completed 240 initial
states and a 600.0397-second soak with 3,781 additional states and 3,780 changed
images, then passed the final empty-arbiter assertion. Full raw logs still
contained removed-RNA callbacks/destructor errors. The independent evidence
review therefore supports bounded progress and terminal GPU retirement only.
[Subscription successor](RNA_SUBSCRIPTION_RETIREMENT.md) `c042026` addresses
those remaining CPU lifecycle errors; its native results are recorded in the
[continuation closeout](SESSION_20261130_CONTINUATION.md). The `c042026`
instrumented run completed its 240-state prefix and 600.0251-second soak
(3,972 new states/3,971 changed images), passed final arbiter retirement,
exited 0, and retained unchanged inputs and a clean released lease. Independent
whole-log review found no RNA/callback/destructor/traceback errors. This is
functional experimental proof, without full renderer/performance acceptance.

Continuation of the 27 November 300-minute allocation email and the accepted
FSPT roadmap. P0 remains complete at `1995a754`. Recovery began at `e2ca2c70`;
the transient-capture product repair `84c48b05`, canonical worktree and
untracked evidence were preserved.

## Exact change

Experiment `88e79956ca67860192925eab8074530ca7695011` changes the async Live
acceptance verifier and its host tests only. No add-on, solver, demo, production
gate, package or frozen acceptance threshold changed. It is disabled by default;
the new CLI option is `--audit-worker`.

The retained predecessor trace identified synchronous independent geometry
auditing as a substantial part of capture time. This experiment leaves the
evaluated mesh read, world transform, mesh release and publication-stamp checks
on Blender's main thread. A single worker hashes immutable CPU arrays and the
captured immutable snapshot, checks equality and returns a scalar receipt.
Draw observation rejects pending, dropped, missing, mismatched or relabelled
audits. It still validates the image's actual source, original draw timestamp,
250 ms retention and unchanged 10-second progress guard.

At most two audits and 256 MiB of conservative array/scratch reservations can
be outstanding. Admission happens before reading Blender arrays; saturation
drops an observation without blocking capture. The budget covers snapshot
owners, conversion/copy temporaries and triangle-expanded digest work. It is
not a bound on Blender's mesh owner, Python/process RSS or renderer/GPU memory.
Worker errors propagate; successful completion drains and closes the worker.
Failed acceptance retains the established nonzero process exit.

## Controls and verification

| Requirement | Control | Boundary |
| --- | --- | --- |
| No ordinary main-thread wait | Event-blocked worker, nonblocking poll and saturation | Real Python thread, host |
| Bounded jobs/bytes | Two-job and byte rejection; vertex-heavy conversion reservation | Host |
| Actual independent geometry | Changed positions rejected; matching points/topology accepted | Host arrays |
| Immutable ownership | Mutation of original arrays cannot change captured copies; write flag cannot be restored | Main-thread extraction double |
| Mesh lifetime | Evaluated mesh cleared after success and rejected reservation | Host Blender double |
| Source identity | Foreign snapshot receipt rejected; original draw/publication checks retained | Host plus existing native verifier |
| Failure propagation | Worker exception reaches observer; no successful receipt manufactured | Real Python thread |
| User workflow | Normal rendered viewport, 240 states and 600-second soak, independent audited draws | Windows Blender/CUDA; progress completed, final retirement FAILED |

The initial three missing-worker controls failed, then passed. The independent
ownership/reservation control failed before its implementation, then passed.
Review found the first world-transform reservation underestimated temporary
arrays for vertex-heavy meshes. The new negative control reproduced the
missing reservation; the conservative bound passes it. No other important
review finding was reported.

Linux renderer/gate suite on the final implementation: **814 passed, 41
runtime-dependent skips**, 50.20 seconds. Full host discovery without an
explicit CPU device selected: **4,651 passed, 98 skipped, 377 CUDA/Blender
deselected**, four warnings, 219.99 seconds. With `CUDA_VISIBLE_DEVICES=-1`
and `FLUIDSIM_TEST_DEVICE=cpu`, the final host run passed **4,684 tests**, with
66 skips, 377 CUDA/Blender deselections and four warnings in 207.73 seconds.
The native results are recorded below after completion. These source results do not
qualify Blender, CUDA, installed packages or performance.

The changed test passes Ruff. The acceptance script retains the exact three
pre-existing BLE001 diagnostics; baseline/candidate diagnostic tuples match.
Compilation and `git diff --check` pass.

## Native run and rerun

Source-frozen run root:
`E:/Codex/FluidSim-FSPT-20261130/audit-worker-88e7995/`.
The controller pins the retained Blender, bundled Python and Warp wheel hashes,
uses private profiles/caches/temp, records source before/after and requests
normal exclusive BGATE admission. No user session is stopped or reconfigured.
Raw controller: `E:/Codex/FluidSim-FSPT-20261130/audit_worker_controller.py`.

The first Windows renderer/gate attempt reached its 240-second controller
deadline before a summary. It is retained without a pass claim. The focused
successor (`audit-worker-88e7995-focused/`) passed all **11 audit controls** in
0.94 seconds and proceeded to a real Blender/CUDA run after exclusive
admission. The separate broader CPU retry passed **855 tests, zero skips**,
exit 0, in 239.89 seconds with unchanged frozen source inputs. It used the
same exact source with a 600-second deadline
(`audit-worker-88e7995-windows-host/`).

Windows native bytes retain product source fingerprint
`c90a11508acfb6b23f5225887052193121d20a2808a14d5c0cc9484615798bb7`,
unchanged from the `84c48b05` product. Its new verifier fingerprint is
`211a5792158492ae322be575c4b23043bc43c565e3db0402d9de93aa6d2d5d72`.
Windows checkout line endings differ from this Linux checkout for some files;
the two environments' raw fingerprints and byte hashes are retained separately.
The common Git commit alone is not asserted as byte equality across hosts.

Independent native input/distribution review produced
`reviewed-provenance-88e7995.json`, SHA-256
`427a3ae99ecc527d2741107514f13abfe8900aee6dc49906dab841a309b3e189`,
and `independent-input-observations-88e7995.json`, SHA-256
`46cc3212172f5f2a75f09606b2c23da70d30136374489a450d04a3c49119816e`,
under the native E: evidence root. It verified the frozen native inputs and
retained official Blender distribution, installed/archive-member executable
and bundled Python, and locked Warp wheel. Its scope is input/distribution
review, not a passing native workflow or performance result.

The completed initial sequence has 240 distinct geometries and 240 distinct
images. Raw recorded median/max image-progress gaps are 0.232860/1.150426
seconds; median/worst solver-state-to-draw age is 0.178568/0.258142 seconds.
All 240 initial images were retained-source presentations. These are
instrumented, reduced-resolution functional observations (525×298, one sample,
six bounces), not the frozen 1080p performance workload. Even this restricted
prefix exceeds the frozen 250 ms worst-age target. No timing improvement is
attributed without a matched same-product baseline.

The `soak-000` original screenshot shows the waiting framebuffer after the
250 ms retained-image guard withheld an image. It is diagnostic evidence;
accepted raw images and progress counts do not turn it into a clean visual
workflow pass. Keep original screenshots and the accepted image arrays with
their separate timestamps and identities.

The acceptance command, after the established runtime/profile setup and
exclusive admission, is:

```text
blender --python-use-system-env --factory-startup --python-exit-code 1
  --python tests/acceptance/blender_fspt_async_live_acceptance.py --
  --json-out <new-owned-output>/acceptance.json --addon-root <exact-checkout>
  --blend <exact-checkout>/demos/dam_break.blend --states 240
  --soak-seconds 600 --deadline 1200 --audit-worker
```

This is an instrumentation experiment. A positive result would establish only
the stated functional workflow with this verifier. A matched native baseline
comparison is still required before attributing any presentation improvement
to reduced audit interference. The earlier synchronous soak failure's root
cause remains unproven.

## Remaining roadmap scope

Sustained ordinary Live, default GPU surface eligibility, per-asset
acceleration/refit, complete optics/material/lighting coverage, all required
passes/alpha/240-frame export, installed FSPT GPU execution, Linux runtime and
the normal full production/performance gate remain open. Existing provisional
`84c48b05` packages retain their original exact hashes and scope; this verifier
change does not create a new product package or qualify a release.

The representative image remains Provisional. The next owned capture is an
admitted exact-source Live run with original screenshots, source/runtime/scene
captions and raw timing. There is no new visible-output claim from host tests.
