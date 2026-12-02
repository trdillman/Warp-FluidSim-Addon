# FSPT-091 — Qualify RTX diagnostic parity and native resource lifetime

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Current-process native execution and lifetime proof are mandatory before considering product use. |
| Phase / milestones | M4 / M4 |
| Environment | WIN_GPU |
| Required baseline | False |
| Dependencies | [FSPT-090](FSPT-090.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [85, 170] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** A bounded current-runtime RTX product integration candidate is selected; this does not authorize changing Blender, Python, Warp or adopting RTX for release.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_p0_runtime_acceptance.py
2. tests/acceptance/blender_fspt_persistent_assets.py
3. PROPOSED:tests/acceptance/blender_fspt_rtx_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Extend the existing native acceptance inventory with the selected product adapter rather than replaying only the P0 triangle probe.
3. Compare supported diagnostic scenes/flat ray winners with the software reference and exercise changing topology, delayed readers, failed build/dispatch and exact device identity.
4. Measure actual completed build/trace durations, dependency footprint and retained allocation peaks with original raw results.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. All supported diagnostic primitive/material winners and declared numeric image comparisons match the shared reference.
2. Native source-copy, build/trace and teardown lifetimes pass on the actual fixed runtime.
3. Evidence identifies this exact adapter/payload and does not claim full optical/product qualification.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify RTX diagnostic parity and native resource lifetime implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-091/native-rtx-diagnostic-qualification.json
2. artifacts/fspt-execution/FSPT-091/reference-candidate-images.npz
3. artifacts/fspt-execution/FSPT-091/rtx-stage-events.jsonl
4. artifacts/fspt-execution/FSPT-091/rtx-memory-samples.jsonl
5. artifacts/fspt-execution/FSPT-091/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507#final-gpu-surface-protocol
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
3. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#9-evidence-and-executable-controls

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:gpu
4. native:rtx-candidate

**Negative control:** Use wrong-device geometry and a delayed-reader replacement fault; both must be refused safely by the actual adapter.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
