# FSPT allocation continuation — 30 November 2026

This continues the 27 November allocation email's request to implement as much
of the remaining FSPT milestones and related tests as possible. The accepted
[implementation plan](../superpowers/plans/2026-11-27-fspt-p0-and-persistent-live.md)
remains authoritative. P0 was already complete at `1995a754`; this session
advances the asynchronous Live and qualification work. It does not close P2–P6.

## Preserved work and implementation

The active checkout was recovered at `e2ca2c70` on
`experimental/fspt-p1-20261125`, draft [PR 89](https://github.com/trdillman/Warp-FluidSim-Addon/pull/89).
The earlier transient-capture fix `84c48b05`, canonical Windows checkout,
untracked agent files, native evidence and historical packages were preserved.
No solver settings, solver kernels, image-quality limits or production
acceptance thresholds changed. No merge or release was performed.

| Commit | Change |
| --- | --- |
| `88e79956ca67860192925eab8074530ca7695011` | Opt-in bounded independent geometry audit worker in the Live acceptance verifier. Main-thread mesh extraction remains independent; two jobs/256 MiB conservative reservations; immutable arrays; mismatches/errors fail. Default synchronous verifier unchanged. |
| `0f70fc43d6c7b4806da836ed5d07e97805f0a9bf` | Retire independent viewport owners when removed Blender RNA prevents engine cleanup from reaching them. Failed checked CUDA retirement retains ownership. |
| `c04202628c8729b15a7ae85fbaac8d47aa50a823` | Keep unsubscribe callbacks independently reachable after RNA removal and partial close. Defer publication cleanup to the main thread, retain its idle timer service, isolate failed orphan cleanup and preserve healthy peer subscriptions. |

[Audit experiment](AUDIT_WORKER_EXPERIMENT.md) ·
[GPU-owner repair](RNA_RETIREMENT_REPAIR.md) ·
[Subscription repair](RNA_SUBSCRIPTION_RETIREMENT.md)

## Final source verification

Exact implementation: `c04202628c8729b15a7ae85fbaac8d47aa50a823`.

| Environment/boundary | Result |
| --- | --- |
| Linux Python 3.12.14, Warp 1.19.0, explicit CPU, `-m 'not cuda and not blender'` | **4,698 passed**, 66 skipped, 377 deselected, four warnings; 214.68 s. |
| Linux renderer/gate suite | **828 passed**, 41 runtime-dependent skips; 53.63 s. |
| Focused lifecycle/Final/boundary suite | **67 passed**; 0.75 s. |
| Windows bundled Python 3.13.13 CPU, lifecycle/Final/boundary/audit controls | **78 passed**, no skips; 2.81 s. |
| Product/new-test Ruff and whitespace | Passed. Acceptance script retains its three pre-existing Ruff diagnostics, with unchanged baseline/candidate tuples. |

Controls rejected their predecessors before repair. Independent reviews
identified the worker scratch-memory underestimate and the subscription
candidate's idle-timer/error-isolation gaps; targeted red/green controls cover
the repairs. Host doubles reproduce invalid RNA; native results are separate.

Linux logs and its raw-byte source freeze are in
[`evidence/fspt-audit-worker-20261130`](../../evidence/fspt-audit-worker-20261130).
Native Windows inputs were independently reviewed: 886 relevant files, clean
detached `E:/fsptsub-20261130`, canonical C: at the same Git commit, exact
three-file delta and normalized matches to Linux. Raw line endings differ
between platforms; fingerprints are environment-specific.

- Windows source: `ae9681e56663b09ccfb3ab3966321c3462bfab43558f9cd5211636ea5d7d7eff`.
- Windows verifier: `5aa17b47664e47868bf69e8aab1afa749d1142ef84f05acb136c98e1c6eafe62`.
- Native provenance: `reviewed-provenance-c042026.json`, SHA-256 `f1210b0acb4b1db49a856578d931ce0f4188ed629f9ceb813651c403d29ecc04`.
- Input observations: `independent-input-observations-c042026.json`, SHA-256 `c77de832cccdd21e4c46a85802b0a4c0d881bc96ecb24a73a814d60756a54ce1`.
- Controller supplement: `independent-controller-observations-c042026.json`, SHA-256 `46de3341cfb538638ce5db5193c664e659157f8a2a7319c87cd802d487535e91`. All three E: orchestration helpers match the C:/earlier E: originals. The initial observation honestly retains their earlier absent-at-scan state.

## Native acceptance and failed attempts

All new native evidence lives under `E:/Codex/FluidSim-FSPT-20261130/`.
Private E: profiles/temp/cache and short detached checkouts avoid the nearly
full C: drive. Official Blender executable/bundled Python and the locked Warp
wheel were rehashed; retained official distribution evidence was reviewed.
Normal BGATE exclusive admission and unchanged guards remain mandatory.

| Exact source/lane | Recorded outcome |
| --- | --- |
| `88e7995` audit-worker Live | **FAILED overall.** 240 distinct initial geometry/image pairs and 600.0275 s soak (3,862 new states/3,861 changed images), then final empty-arbiter assertion failed. Lease `89f8e840fd50`: released, clean, 611 samples, child exit 1. |
| `0f70fc4` audit-worker Live | **Bounded progress and terminal GPU retirement verified.** 240 distinct initial geometry/image pairs; 600.0397 s soak, 3,781 new states/3,780 changed images; exit 0. Lease `8e94893abe87`: released, clean, 423 samples. Raw logs still contain removed-RNA callback/destructor errors. This is not a clean subscription-lifecycle pass. |
| `88e7995` normal production | **FAILED** in CUDA regression compilation: NVRTC could not write its C: PCH (`No space left on device`), then build error 6. 49 tests failed/35 passed in that batch; no physics-regression inference. |
| `0f70fc4` normal production on E: | **INTERRUPTED/UNQUALIFIED.** CUDA regression batch and several native lanes emitted pass results, including device/Final handoff and 50-cycle viewport. Outer controller's BGATE renew command timed out after 15 s and stopped its owned children. Ordinary synchronous Live report remains RUNNING/incomplete (240 prefix plus 1,087 soak states/1,086 changed images). Final released lease `64013abcd34e` is contaminated: unproven foreign Blender PID 24492. No full-gate, timing or production pass follows. |
| `c042026` audit-worker Live | **VERIFIED within the instrumented functional scenario.** 240 distinct initial geometry/image pairs; 600.0251 s soak, 3,972 new states/3,971 changed images; exit 0, unchanged inputs. Lease `c86b4e38f374`: released, clean, 630 samples, no contamination. Independent review scanned the entire stdout/stderr: no RNA/callback/destructor/traceback errors. |
| `c042026` normal production | **ABORTED/UNQUALIFIED at paired performance budget.** Outer scope validation rejected GPU contamination. Released lease `8ebca02c72b8`: contaminated, 1,327 samples; one `foreign_gpu_load` sample for PID 56416, unknown process name, 14.4% utilization. It was no longer present at inspection; ownership remains unproven. Owned controller cleanup returned 0. Budget remains incomplete with zero recorded trials; no production/performance pass. |

Within that interrupted final production gate, the default
`synchronous-reference` Live verifier has completed 240 initial states and a
600.0841-second soak with 3,338 additional states/3,337 changed images,
including its teardown assertion. The rendered viewport also passed. These
child results remain subordinate to the contaminated final gate/lease
disposition; they do not themselves grant full production or performance
acceptance. Interactive GUI, saved-demo playback and rigid-body authoring
also emitted their pass results before the budget interruption.

The native independent predecessor adjudication rehashed 271 referenced
originals and recomputed 256 NPY image hashes. It found 240 distinct initial
geometry/image pairs and preserved the separate ten retained soak samples and
streaming aggregate. Its SHA-256 is
`aaad60017139dc052b6963a70a26726a46cbb27e92fb389f2f0d49168686e2bf`.
It supports progress/arbiter retirement, not every allocation or subscription.

The independent final-source adjudication is
`independent-adjudication-c042026.json`, SHA-256
`735f40f93d520210fc4b2e533fe518f1a3a1a047f7eb0a394cdd1bfb60bbcce5`.
It confirms exact before/after inputs, rehashes all 271 retained originals,
recomputes 256 NPY pixel hashes and 239 initial image deltas, and preserves
the distinction between the soak aggregate and ten retained soak samples.
This proves the stated scenario and final empty arbiter. A separate
50-cycle observer was required to check additional ownership ledgers; quiet
logs alone did not establish their retirement.

The separate native 50-cycle viewport run with the additional read-only
cleanup observer **passed**, exit 0, under clean released lease
`493683739ea7` (81 samples). At shutdown, all six observed counts were zero:
view lifetimes, coordinator views, retirement failures, failed Final owners,
engine surface callbacks and device resources. Source inputs remained exact
before/after in the isolated checkout. This verifies those named ledgers for
that evaluated-route scenario, not every process/GPU allocation or the
disabled optional route. Its original report and `terminal-ledger.json` are
under `ledger-c042026-isolated/`.

The worker verifier is an experiment, disabled by default. The acceptance
workload is reduced resolution/one sample/six bounces. Neither a successful
soak nor raw timing from it qualifies the frozen 1080p joint performance
workload. The `88e7995` worst initial state-to-draw age was 258.142 ms, above
the 250 ms target. The final `c042026` instrumented prefix recorded
169.187/231.229 ms median/worst age and 219.662/1,075.845 ms median/maximum
image-progress gaps. These are reduced-quality functional observations, not
the authoritative frozen workload or a matched improvement comparison.
The predecessor's `soak-000` screenshot shows the guarded waiting image;
it is diagnostic evidence, not a clean representative image.

Visual inspection of the final-source originals also limits the claim:
`live-240-screenshot.png` shows the purple waiting framebuffer with the
250 ms guard message, whereas `soak-540-screenshot.png` shows the fluid
surface with visible one-sample noise. The accepted NPY images and source
timestamps remain separate proof. This is not a clean continuous-display or
artist-quality pass. Original PNGs were not modified; the following JPEGs
are 960×540 inspection copies only.

| Initial 240-state screenshot: waiting guard | Late-soak screenshot: rendered surface |
| --- | --- |
| ![Initial screenshot with waiting framebuffer](../../evidence/fspt-audit-worker-20261130/inspection/live-240.jpg) | ![Late-soak screenshot with one-sample fluid surface](../../evidence/fspt-audit-worker-20261130/inspection/soak-540.jpg) |

## Provisional packages

The intermediate `0f70fc4` canonical CPU builder and generic Windows double
install/register/smoke/uninstall passed. Original split archives and receipts
remain in `package-0f70fc4/`; these packages predate the subscription repair.
The exact final-source `c042026` canonical CPU builder and fresh Windows
double install/register/smoke/uninstall also passed. Both archives contain
202 source-matching Python members and all nine committed demos. These are
provisional artifacts; a builder `release_ready` field does not waive the
failed normal gate or establish installed FSPT GPU acceptance. Linux is
archive-inspected only.

| Archive under `package-c042026/archives/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `fluidsim_warp-4.1.0-windows_x64.zip` | 8,485,897 | `01e243496a5d176f74f77767592abc76cb608fca64b1a2e838f65a22408fd9d9` |
| `fluidsim_warp-4.1.0-linux_x64.zip` | 8,485,899 | `5ee8039fe5f97609edba12c9e3b7dc8ac35b6b368daf265ba01551a74b205eef` |

Original builder, staged source freezes, install and uninstall receipts remain
beside the archives. Generic installed smoke does not qualify installed FSPT
GPU execution.

Independent closeout review rehashed the actual ZIPs, compared every Python
member and demo with the frozen source, checked two distinct fresh Windows
CPU smoke processes and uninstall, and verified the isolated native ledger
originals and logs. Original receipt:
`independent-closeout-c042026.json`, SHA-256
`cf6c4cf46c26b6162ad9f74cf537c9fd058a641ecb9a1bf17329faa61701e5c0`.
It explicitly retains the failed contaminated normal gate, incomplete budget
and unproven PID ownership. Component results are not stitched into a full pass.

## Remaining gates and restart

P0 stays complete. Continuous artist-quality Live, default
GPU-surface eligibility, persistent per-asset acceleration/refit, full
optics/material/light coverage, all required passes/alpha/240-frame exports,
installed FSPT GPU execution, Linux installed/native runtime, and the full
normal production/performance gate remain open until their own evidence passes.
The representative image remains provisional. No realtime claim follows.

Continue from the committed experimental branch. The unresolved normal-gate
block is the unproven scope of PID 56416 at performance-budget startup. Its
exit prevents retrospective live creation-time/parent inspection; neither a
PID guess nor successful earlier child markers waive the contaminated lease.
Preserve each run with its
own source/verifier/runtime/lease identity and original images. Retry blocked
GPU lanes only through normal quiet exclusive admission. Do not terminate an
unproven Blender process or lower retention/progress guards. Keep E: owned
outputs and private profiles separate from the active C: checkout. The failed
owned C: controller profile was moved to E: with all 35 file hashes verified;
unrelated storage was not removed.

End-task storage telemetry completed on both hosts. Native C: free space was
193,667,072 bytes and E: free space was 71,353,085,952 bytes. The 11 native
warnings remain diagnostics; no deletion was performed. Completed owned
roots are marked retained with their initial ownership metadata preserved.
Raw binary originals, archives, private profiles and failed attempts stay
under their native E: paths. The Git checkpoint contains source, text receipts
and clearly labelled inspection copies, not the full native image payloads.

The retained native text/controller packet is
`E:/Codex/FluidSim-FSPT-20261130/evidence-c042026-final-text.zip`:
827,580 bytes, SHA-256
`474152a84aca18424d0afaaa45131195741f3992ca53bb9b4e7211a503349eb9`.
It contains 174 text/controller files and indexes 609 original binary files
without including their payloads. The tracked source and receipt checkpoint
is on the existing experimental GitHub branch/PR; restore the implementation
at `c04202628c8729b15a7ae85fbaac8d47aa50a823` before native reruns and verify
the environment-specific fingerprints above.

## Later runtime recovery and installed continuation

The follow-on continuation recovered the missing exact pinned Windows wheel/site, preserved the final product source and reran the normal full gate. That gate failed a new unattributed GPU contamination event before completing Live or reaching performance measurement. Separate installed Windows GPU optical/async checks and a 50-cycle viewport component have new evidence. Read [runtime recovery and terminal gate receipts](RUNTIME_RECOVERY_20261130.md) and [installed acceptance](INSTALLED_C042026_20261130.md) for exact identities, failed attempts, current Live outcome and cloud checkpoints. The older results above remain bound to their own trials.
