# FSPT-530 — All ten passes, 32-bit linear premultiplied EXR, 16-bit display straight-alpha PNG and independent compositing

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | The delivered package must exercise actual pass semantics and full sequences through independent readers. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-432](FSPT-432.md), [FSPT-192](FSPT-192.md), [FSPT-211](FSPT-211.md) |
| Advisory effort | [90, 240] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "windows_x64",
  "case": "ten_pass_color_alpha"
}
```

## Inputs

1. Exact acceptance runners implemented by appearance/export owners, frozen references and independent readers.
2. Execute only this named instance: {"case": "ten_pass_color_alpha", "platform": "windows_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. tests/acceptance/blender_fspt_acceptance.py
2. tests/acceptance/blender_cache_export_pipeline.py
3. tests/acceptance/blender_cache_vdb_export_acceptance.py
4. tests/acceptance/blender_alembic_export_acceptance.py
5. tests/acceptance/blender_usd_export_acceptance.py
6. tools/gate/fspt_evidence.py
7. docs/fspt/P0_ACCEPTANCE_CONTRACT.md
8. tests/render/fixtures/fspt_acceptance_contract_v1.json

## Work steps

1. Verify fresh installed identity and render the frozen pass/coverage/color fixtures through the actual public export workflow.
2. Independently reopen Combined, Alpha, Depth, Normal, Albedo, Emission, Environment, Direct, Indirect and Transmission and check their exact path/first-hit/no-hit meanings.
3. Verify Combined RGB=Emission+Environment+Direct+Indirect and that Transmission overlaps Direct+Indirect rather than being added twice.
4. Reopen32-bit scene-linear premultiplied EXR and16-bit display-referred straight-alpha PNG; check active-transform-once, zero-alpha/HDR and checkerboard/colored-background compositing.
5. Retain actual files/readers/results and conclusive cleanup for this pass/color/alpha instance.

## Proven completion gate

1. All ten named passes exist with the frozen exact semantics; first-hit normals/albedo/depth and no-hit values are correct.
2. Combined additive identity holds before display transform; Transmission is a diagnostic subset and not an extra addend.
3. Glass retains geometric coverage; transparent/opaque film, material alpha/cutouts and antialiasing match independent references.
4. Independent readers confirm32-bit linear premultiplied EXR,16-bit display straight-alpha PNG and exactly one active color transform including zero-alpha and HDR/background compositing.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: All ten passes, 32-bit linear premultiplied EXR, 16-bit display straight-alpha PNG and independent compositing.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-534_ten_pass_color_alpha/ten-pass-native-result.json
2. FSPT-534_ten_pass_color_alpha/independent-reader-results.json
3. FSPT-534_ten_pass_color_alpha/actual-exr-png-manifest.json
4. FSPT-534_ten_pass_color_alpha/hdr-alpha-composites.json
5. FSPT-534_ten_pass_color_alpha/terminal.json

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6–9
2. tests/render/fixtures/fspt_acceptance_contract_v1.json export/quality/required_product_compatibility
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract

## Shared resource locks

1. native-gpu-exclusive
2. native:gpu
3. owned-export-output
4. private-installation
5. windows-blender-owned-job

**Negative control:** Deliberately double-transform a PNG, double-add Transmission or corrupt a no-hit/zero-alpha value in copied controls; the independent reader checks reject each intended defect.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
