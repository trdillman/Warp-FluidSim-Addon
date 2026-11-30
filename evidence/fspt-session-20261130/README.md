# FSPT continuation evidence — 30 November 2026

Product source: `84c48b057eac246183db81fa169fbf86d3c9e68e`, existing experimental
branch / draft PR 89. [Scope, results, hashes and open gates](../../docs/fspt/SESSION_20261130.md).
P0 was previously complete. This packet does not close P2–P6.

| Record | Exact boundary |
| --- | --- |
| `native-candidate-cpu-binding.json` | All 885 frozen native inputs match the Windows CPU snapshot. |
| `windows-cpu-result.json`, `windows-cpu-runtime.json` | 505 focused Windows CPU checks, no skips, bundled Python 3.13.13, actual Warp 1.19.0 CPU import. |
| `host-suite.log.txt` | Linux host suite: 4,677 passed, 66 skipped, 377 deselected. |
| `render-suite-final.log.txt` | Final Linux renderer/verifier suite: 503 passed, two Windows-specific skips. |
| `transient-capture-red.log.txt`, `transient-capture-green.log.txt` | The strengthened transient-source tests reject the predecessor; the candidate passes 36 engine-boundary checks. |
| `provisional-package-receipt.json`, `windows-installed-smoke.json` | Exact 84c48b05 canonical build; 767 tests / seven skips; two fresh generic Windows CPU install/register/uninstall smokes. Linux archive inspected. No installed GPU claim. |
| `reviewed-provenance.json`, `independent-input-observations.json` | Independent source/distribution input review; not runtime or release acceptance. |
| `diagnostic-admission.json` | Baseline 35763d1d diagnostic: broker exit 75 after 600-second wait, no Blender acceptance or lease, unchanged source. Wrapper FINISHED means termination only. |
| `production-status.json`, `production-lease-acquire.stdout.json` | Successor normal production: acquisition exit 75 after 300.05 seconds, abandoned request, no grant/sample/child gate. Wrapper FAILED means admission failed. |

Linux commands used `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 CUDA_VISIBLE_DEVICES=-1
FLUIDSIM_TEST_DEVICE=cpu` with Python 3.12.14 and Warp 1.19.0. The broad selector
was `python -m pytest -q -m 'not cuda and not blender'`; focused commands ran
`tests/render` and `tests/gate/test_fspt_{report_gate,evidence,device_viewport_verifier}.py`.
The Windows command and loaded module paths are in the raw receipts.

Original native evidence and both ZIPs remain under
`E:/Codex/FluidSim-FSPT-20261130/`. Existing failed Live originals remain in
their original 28 November run. No new GUI screenshots were possible before
admission. The next capture belongs to the runtime qualification owner: an
admitted exact-source Live failure/recovery sequence with unedited originals.

`SHA256SUMS.json` binds the packet files. Package ZIP hashes are recorded in the
provisional receipt and were independently recomputed. No thresholds or normal
production command were weakened, no foreign process was stopped, and no merge
or release is claimed.
