# FSPT-423 — Freeze final product capability and supported-platform requirements

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Release coverage must include every product endpoint, not only previously wired smoke tests. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | DOC |
| Required baseline | True |
| Dependencies | [FSPT-001](FSPT-001.md), [FSPT-123](FSPT-123.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact candidate and declared Windows/Linux NVIDIA support; frozen route decisions; appearance/export acceptance runner handoffs.
2. Read the current docs/POST_3_0_VERIFICATION.md before qualifying: optional cache SDF-origin metadata must not be invented for legacy caches; historical Jacobi diagnosis is not a production-default change.

## Files / inspected seams

1. tools/run_production_gate.py
2. tools/gate/qualification.py
3. tools/gate/fspt_evidence.py
4. docs/RELEASING.md
5. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
6. tests/render/fixtures/fspt_acceptance_contract_v1.json
7. docs/POST_3_0_VERIFICATION.md

## Work steps

1. Map every P2–P6/M1–M7 mandatory requirement to its real public/native/installed verifier and evidence identity.
2. Enumerate Windows and supported native Linux rows, exact Blender/Python/Warp/ABI/backend/transport pins and each claimed installed admission mode.
3. Include production materials/whitewater/lights, Final DOF/motion blur, all ten passes/color/alpha, fresh-process240-frame sequence/resume and joint FSPT performance explicitly.
4. Freeze missing/failed/skipped/duplicate handling and fixture/route/platform applicability before the final gate; unresolved support must remain a required blocker.

## Proven completion gate

1. No required capability is represented only by a declaration test, synthetic P0 buffer or generic full-gate marker.
2. Windows and native installed Linux qualification remain distinct required matrix rows; Linux ZIP inspection cannot close Linux runtime.
3. Established CUDA/evaluated claims have no optional gateway prerequisite; selected new routes have explicit conditional mode/transport requirements.

## Outputs

1. required-product-capabilities.json
2. platform-route-support-matrix.json

## Evidence to submit

1. required-product-capabilities.json
2. platform-route-support-matrix.json
3. final-coverage-review.md

## Source requirements

1. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Regression tests and release enforcement; Export and packaging contract
2. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — Release acceptance
3. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7–9

## Shared resource locks

1. file:docs/POST_3_0_VERIFICATION.md
2. file:docs/RELEASING.md
3. file:tools/gate/fspt_evidence.py
4. file:tools/gate/qualification.py
5. file:tools/run_production_gate.py
6. production-gate-contract-writer

**Negative control:** Omit native Final-camera or ten-pass/240-frame/joint-performance results from a copied requirement map; completeness validation rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
