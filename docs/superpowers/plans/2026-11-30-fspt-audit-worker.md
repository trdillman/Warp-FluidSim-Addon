# FSPT bounded independent audit experiment

Continue Task 2/5 of the accepted 27 November plan. Preserve P0 closure and
all product code, limits, previous receipts and user work. Existing design and
the continuation request authorize this implementation; no new product design
or lowered acceptance contract is proposed.

- [ ] Reproduce synchronous audit cost boundary with host controls; implement
  an opt-in single-worker audit in the existing async Live verifier.
- [ ] Read evaluated mesh and exact publication identity on Blender's main
  thread. Transfer only independent immutable arrays and immutable snapshots.
  Admit at most two outstanding audits and 256 MiB conservative array/scratch
  reservations. Saturation drops observations, never blocks or certifies them.
- [ ] Join draws only to successful audits of their captured snapshot. Pending
  audits do not count, mismatches fail, and publication checks/250 ms retained
  age/10-second progress guard remain intact. Close the worker on completion.
- [ ] Run negative, saturation, ownership, thread and lifecycle tests; run the
  renderer/gate and available host suites. Request normal exclusive native
  execution with private profiles; retain any admission failure distinctly.
- [ ] Review final changes, commit/version on the existing experimental line,
  synchronize Windows without overwriting existing work, and retain rerun and
  limitation evidence. Native timing and product qualification remain open
  unless an admitted exact-source run proves them.

Ruling: this is verifier instrumentation, disabled by default, to test the
measured main-thread audit bottleneck. It cannot close product performance or
the unproven soak failure by itself. One source writer owns synchronization.
