# FSPT-261 — Run HOST-01 native 3→0→3 via attach_existing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Run the pinned scenario with complete ownership and graphics/readback evidence. |
| Phase / milestones | Conditional gateway and native interop / LG4 |
| Environment | WIN_GUI_GPU |
| Required baseline | False |
| Dependencies | [FSPT-258](FSPT-258.md), [FSPT-224](FSPT-224.md) |
| Advisory effort | [30, 75] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Native SDK route via attach_existing is selected.

## Inputs

1. Nominated same-candidate SDK manifest; qualified attach_existing admission; actual allowed Windows Blender/CUDA/Vulkan stack.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Admit one private owned Windows GPU job through the reviewed attach_existing path and bind source/wheel/schema/observer/verifier hashes.
2. Execute the recovered HOST-01 native 3→0→3 draw, completion and readback controls without changing their asserted semantics.
3. Retain original raw/readback/capture records, exact adapter context, failure history and sampled ownership coverage.
4. Drain and reconcile process/job/listener and mode-correct lease settlement/retirement before evaluating the receipt.

## Proven completion gate

1. All HOST-01 scenario assertions pass on the nominated candidate and declared mode.
2. Native draw/completion/readback evidence is present; no API-only/model substitution.
3. Terminal process/job/listener/lease result is conclusive and sampled coverage is sufficient for the bounded isolation claim.
4. Delegated cleanup: settle/drain only owned delegated jobs/work, listeners, graphics/native resources and private profiles; retain a correlated receipt that the original owner lease remains unchanged and healthy and that the delegate attempted no owner release.

## Outputs

1. host01-attach_existing.json

## Evidence to submit

1. host01-attach_existing.json
2. host01-attach_existing-raw-originals-manifest.json
3. host01-attach_existing-terminal.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG4
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T7
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Acceptance criteria and evidence to retain

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. windows-blender-owned-job

**Negative control:** Run the recovered required wrong-device/ownership/readiness controls; a startup failure cannot count as the intended negative outcome.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `delegated`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
