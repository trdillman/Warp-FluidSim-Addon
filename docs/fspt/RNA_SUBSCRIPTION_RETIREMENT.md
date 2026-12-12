# Retire subscriptions independently of Blender engine RNA

The `0f70fc4` native audit-worker sequence passed its 240-state prefix,
600.0397-second soak and final empty-arbiter assertion. It recorded 3,781
additional states and 3,780 changed images, with a released clean exclusive
lease. Raw stderr nevertheless retained removed-RNA publication callbacks and
an ignored destructor exception. The finish-scoped error counter was zero
because those errors occurred outside its observation window. This proves
bounded progress and terminal GPU retirement, not quiet subscription cleanup.

The successor keeps surface/device unsubscribe callbacks in an independent
view lifetime record. It retains that record until checked GPU close and CPU
unsubscribe both succeed, including partial engine close before RNA removal.
Publication notifications only queue metadata. The main-thread viewport timer
stays armed while a lifetime exists and performs deferred retirement. Invalid
RNA is handled at observation, timer, history, unregister and destructor
boundaries. Healthy peer subscriptions remain intact.

An ordinary timer attempts a failed orphan close once and retains its checked
owner; explicit history/unregister boundaries may retry. One failure does not
abort healthy peer pumping. Final's request-preserving handoff is unchanged.

Ten host controls reproduce removed RNA, worker/main-thread notification,
partial close, idle timers, failed GPU retirement and explicit recovery. The
initial seven failed against the predecessor. Review exposed idle-timer and
failure-isolation gaps; additional controls reproduced both before repair.
The focused successor suite passes 67 tests. Native validation must inspect
the entire raw stdout/stderr, not just an acceptance JSON or scoped counter.

Exact `c042026` source passed 4,698 Linux CPU tests (66 skips/377
CUDA/Blender deselections), 828 renderer/gate checks (41 skips), and 78 focused
Windows CPU checks. The admitted Windows audit-worker run completed 240
initial states and a 600.0251-second soak with 3,972 additional states and
3,971 changed images, then exited 0 with final arbiter empty. All frozen
inputs remained unchanged; the released lease was clean. Independent review
rehashed every retained original and found no RNA/callback/destructor/traceback
errors anywhere in the full logs. These are bounded functional results;
additional ledger and production results retain their own scope in the
[continuation record](SESSION_20261130_CONTINUATION.md).

Native evidence for the predecessor remains under
`E:/Codex/FluidSim-FSPT-20261130/rna-repair-0f70fc4/`; its independent original
file adjudication is `rna-repair-0f70fc4-independent-adjudication.json`.
This change does not qualify full optics, performance, installed GPU packages,
Linux Blender execution, or a release.
