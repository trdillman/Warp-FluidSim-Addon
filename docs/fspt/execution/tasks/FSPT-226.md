# FSPT-226 — Bind suspended typed launches to bounded Windows jobs

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Process incarnation and containment failures can free or terminate the wrong owner. |
| Phase / milestones | Conditional gateway and native interop / LG1, LG2 |
| Environment | HOST |
| Required baseline | False |
| Dependencies | [FSPT-222](FSPT-222.md), [FSPT-218](FSPT-218.md), [FSPT-221](FSPT-221.md) |
| Advisory effort | [75, 150] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** Gateway v2 workstream is selected; implementation may proceed without enabling or adopting a new runtime route.

## Inputs

1. Discovered typed launcher, reviewed IFEO path and shared launch invariants.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Add controls for executable mismatch, assignment failure, reused PID and failure before binding.
2. Create the reviewed typed child suspended, assign a bounded kill-on-close Windows Job Object and retain the required process/job handles.
3. Verify executable pin, PID and creation FILETIME; register ownership and fence the reservation before any resume.
4. Preserve reviewed IFEO handling without nested acquisition or an uncontained executable path.

## Proven completion gate

1. No child executes before successful containment and exact process-incarnation binding.
2. Resource limits are applied to the owned job and unrelated jobs/profiles are untouched.
3. All pre-resume failure paths retain fenced ownership until cleanup is established.

## Outputs

1. suspended-launch-change.diff
2. launch-containment-contract-results.json

## Evidence to submit

1. launcher.diff
2. suspend-bind-order.json
3. job-resource-limits.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-R4
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — LG-T4

## Shared resource locks

1. external:discovered-controller-or-gateway
2. gateway-source-writer

**Negative control:** Inject assignment/binding failure and PID reuse; no unbound resume occurs and no unrelated process is stopped.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
