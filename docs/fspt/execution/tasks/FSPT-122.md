# FSPT-122 — Qualify a ten-minute integrated Live functional soak

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The frozen functional endurance claim must be demonstrated on the exact integrated candidate with sufficient authorized runtime. |
| Phase / milestones | M5 / M5 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-119](FSPT-119.md), [FSPT-031](FSPT-031.md), [FSPT-028](FSPT-028.md), [FSPT-005](FSPT-005.md) |
| Advisory effort | [30, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or its explicitly rebound successor; retain historical baseline scopes.
2. Frozen fspt-p0-20261127-v1 and repository AGENTS.md ownership/workflow rules.

## Files / inspected seams

1. tests/acceptance/blender_fspt_async_live_acceptance.py
2. tests/acceptance/blender_fspt_live_acceptance.py

## Work steps

1. Acquire the existing exclusive admission route, bind exact source/runtime/device and a private profile, and reserve sufficient execution plus cleanup time; preserve every terminal attempt.
2. Bind an authorized admission duration that covers startup, initial states, at least 600 seconds of measured sustained Live and positive cleanup reserve.
3. Run the same declared diagnostic profile through changing ordinary GPU output, retaining exact source/image identities and continuous visibility evidence with no hidden quality reductions.
4. Validate the complete soak timeline, resource bounds and safe terminal retirement; keep this functional result separate from the later native-1080p joint performance protocol.
5. Drain only owned work through the existing cleanup route; retain terminal return code, retirement receipts, profile integrity and no-owned-process evidence.

## Proven completion gate

1. At least 600 seconds of sustained advancing Live completes after initial-state acceptance, without crash or unexplained visibility/identity failure.
2. Geometry slots, in-flight work, pending descriptors and retained resources remain bounded throughout.
3. Every missing observation or failed attempt remains explicit; the soak does not claim 24 Hz or joint performance.
4. Native result requires actual stated stimulus, return code 0, valid admission/private-profile receipts and proven safe owned cleanup; a blocked launch is BLOCKED, not PASS.

## Outputs

1. Qualify a ten-minute integrated Live functional soak implementation/qualification result with explicit source-only or native scope.

## Evidence to submit

1. artifacts/fspt-execution/FSPT-122/native-600-second-functional-soak.json
2. artifacts/fspt-execution/FSPT-122/soak-state-image-events.jsonl
3. artifacts/fspt-execution/FSPT-122/soak-capacity-samples.jsonl
4. artifacts/fspt-execution/FSPT-122/original-soak-recording.mp4
5. artifacts/fspt-execution/FSPT-122/admission-runtime-terminal-cleanup.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863#correctness-and-adversarial-tests
2. https://github.com/trdillman/Warp-FluidSim-Addon/blob/a8e92f054f3e9202f733e5e3fe8cb110b3665323/docs/fspt/P0_ACCEPTANCE_CONTRACT.md#5-a-b-c-d-measurement-protocol
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#lease-gateway-requirements-and-conditional-dependencies

## Shared resource locks

1. Blender:owned-private-profile
2. GPU:exclusive-existing-admission
3. native:expanded-live-soak
4. native:gpu

**Negative control:** Provide a 300-second session budget or a receipt that includes startup in the 600-second soak; the runner/evidence review must reject it before false completion.

**If the gate fails:** Retain failing artifacts and the last qualified route; mark this task FAILED or BLOCKED with its exact unmet assertion. Do not widen tolerances, change runtime pins or infer downstream acceptance.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
