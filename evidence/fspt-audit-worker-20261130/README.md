# Allocation continuation evidence

See [the current result and restart record](../../docs/fspt/SESSION_20261130_CONTINUATION.md).
These are retained controls, not a replacement for original native images,
runtime freezes, lease reports or a completed production manifest.

| Files | Executed scope |
| --- | --- |
| `baseline`, `red`, `green`, `ownership-*`, `reservation-*`, `review.txt` | `88e7995` worker implementation and red/green/review controls. |
| `render-gate-final`, `host-cpu-final`, `host-suite` | `88e7995` host suites. `host-suite` did not explicitly force the CPU device and has different skips. |
| `rna-lifecycle-*`, `rna-review`, `rna-render-gate`, `rna-host-cpu` | `0f70fc4` GPU-owner repair controls and host verification. |
| `subscriptions-baseline-red`, `subscriptions-review-red`, `subscriptions-review-green` | Subscription predecessor failures, reviewed candidate failures and final focused 67-test pass. |
| `subscriptions-render-gate-final`, `subscriptions-host-cpu-final` | Final `c042026` suites: 828/4,698 passed respectively. |
| `source-freeze.json`, `subscriptions-linux-source-freeze.json` | Exact Linux byte inventories at `88e7995`/`c042026`. Windows CRLF byte inventories are separate native originals. |
| `linux-environment.json` | Linux runtime/tool versions. |
| `native-predecessor-and-input-receipts.json` | Parsed native predecessor adjudication, intermediate package report and current input/controller provenance, with original file SHA-256 values. JSON copies are reserialized; their file bytes differ from the pinned originals. |
| `native_*_controller.py` | Review copies of current external orchestration scripts; trailing whitespace/EOF normalized. Exact submitted bytes remain native and in the text packet. Dependencies are retained native helpers, independently hash-checked. Their controller paths/profiles are owned and intentionally reject reuse. |
| `native-c042026-live-adjudication.json` | Independent final functional adjudication: all originals rehashed, exact frozen inputs, whole logs and terminal lease. |
| `native-final-closeout-review.json` | Independent final normal-gate, package and isolated ledger disposition. Normal gate remains failed; component results are not combined into a pass. |
| `native-text-packet-receipt.json` | Exact native text/controller ZIP identity and binary-original index count. The ZIP contains no original image payloads. |
| `visual-inspection.json`, `inspection/*.jpg` | Native original PNG identities and downscaled JPEG review copies. Initial screenshot has the waiting guard; late-soak screenshot has a noisy one-sample fluid surface. These copies do not replace original PNG/NPY proof. |
| `ownership-reconciliation-phase1.json` | Completed owned roots marked retained; initial metadata preserved. Controller `FINISHED` means terminal, so inspect its return code and lease before inferring success. |
| `analyze_report.py` | Diagnostic summary only; does not grant performance acceptance. |

`.txt` files mirror local logs with trailing whitespace normalized for review.
Exact raw bytes remain in the ignored `.log` originals. Those files retain
intermediate fixtures, deadlines and the first final-suite invocation that
rejected an invalid `gpu` marker before collecting tests. The corrected final
suite uses `not cuda and not blender`. Failed setup/incomplete invocations are
not counted as passing product tests. No pre-existing failures were deleted.

The first ledger controller was stopped while waiting, before GPU admission,
and retained as `CANCELLED_BEFORE_GPU`. Its successor uses a separate clean
checkout so the normal gate's demo rebuilds cannot change its frozen inputs.
The isolated observer entry wraps the unchanged viewport gate's original
unregister with read-only zero-ledger assertions. It adds checks and does not
bypass the original assertions. Its output has a separate executed identity.

Native base: `E:/Codex/FluidSim-FSPT-20261130/` on the user's Windows machine.
Source before/after, original reports, PNG/NPY/EXR files, process output and
leases stay beside each exact run. The `88e7995` retained text/evidence index
archive `evidence-88e7995-final.zip` is 599,842 bytes, SHA-256
`0f6599e6a3b52ebe87cb61c75346a1a4d44bcfe6c6f1e1a5bbd91cf722499d9d`.
Its binary originals remain at their native paths; it contains their manifest,
not the image payloads. Preserve that distinction during recovery.
