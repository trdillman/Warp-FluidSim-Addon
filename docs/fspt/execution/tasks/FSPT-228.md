# FSPT-228 — Freeze the actual supported RGBA shared-image interoperability route

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Geometry transport and positions_texture do not prove image-handle or graphics lifetime support. |
| Phase / milestones | Conditional gateway and native interop / M4 |
| Environment | DOC |
| Required baseline | False |
| Dependencies | [FSPT-224](FSPT-224.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

**Condition (evidence):** RGBA shared-image display is selected for feasibility work.

## Inputs

1. Observed target-runtime APIs and nominated SDK candidate; existing pinned-host route remains available.

## Files / inspected seams

1. EXTERNAL: FSPT-214 gateway-source-manifest.json; exact gateway/broker/SDK source and test paths, never guessed FSPT paths

## Work steps

1. Inspect actual advertised SDK/native capability for RGBA images rather than assuming a geometry texture is a display surface.
2. Freeze supported native handle types, import/export ownership, CUDA/Vulkan adapter/context matching and semaphore/fence semantics.
3. Specify resize, color interpretation, close/reimport, device-loss and teardown behavior on the exact supported route.
4. Produce a bounded implementable probe plan or a measured Blocked result; preserve the evaluated/CUDA/pinned-host baseline.

## Proven completion gate

1. Every selected handle/synchronization API is grounded in observed source/runtime capability.
2. RGBA image ownership remains distinct from mesh transport and gateway reservation ownership.
3. An unavailable API blocks only optional shared-image adoption.

## Outputs

1. rgba-interop-contract.json
2. rgba-feasibility-decision.json

## Evidence to submit

1. rgba-interop-contract.json
2. actual-api-source-index.json
3. rgba-feasibility-decision.json

## Source requirements

1. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Resource ownership and synchronization
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Task 5
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Untested assumptions and decision gates

## Shared resource locks

1. sdk-source-writer

**Negative control:** A positions-only/mesh texture or unmatched adapter cannot satisfy the RGBA capability record.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
