# FSPT-529 — Required materials/lights/media/whitewater, analytic/image/temporal gates, Final DOF and motion blur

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
  "case": "optics_final_camera"
}
```

## Inputs

1. Exact acceptance runners implemented by appearance/export owners, frozen references and independent readers.
2. Execute only this named instance: {"case": "optics_final_camera", "platform": "windows_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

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

1. Verify the exact fresh installed candidate and run the accepted production appearance/optical/Final-camera fixtures through its actual public renderer.
2. Compare required materials/lights/media/whitewater and optical output to independent analytic and converged same-build references with frozen masks/seed groups.
3. Exercise the exact thin-lens DOF and owned time-sampled motion-blur fixtures, including topology births/deaths without render-triggered solver steps.
4. Retain original raw/temporal results, numerical uncertainty and conclusive owned terminal evidence for this optics/camera instance.

## Proven completion gate

1. Required production material/light/normal/attribute/whitewater/media coverage passes; no silent generic material or hidden required channel substitution.
2. Fresnel≤0.005, slab transmission≤0.02, Snell≤0.25° and TIR leakage≤0.0001 meet99% confidence with half-width≤quarter tolerance and≥1048576 stochastic rays where required.
3. Profile-specific ordinary/caustic NMAE, thin precision/recall≥0.95 and temporal disocclusion residual≤0.02 after two new frames pass with independent frozen masks/references.
4. Final DOF circle error≤0.5px and≤5% for reference circles≥2px; motion blur endpoint≤0.5px, centroid≤0.25px and energy error≤2%; exact owned time samples and state restoration pass.
5. Acquired cleanup: stop submissions, drain owned work, prove owned process/job disappearance and listener/resource/profile retirement, then retire the acquired reservation with a correlated terminal receipt; uncertain cleanup remains fenced.

## Outputs

1. One independently reviewable result for this exact instance: Required materials/lights/media/whitewater, analytic/image/temporal gates, Final DOF and motion blur.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. FSPT-534_optics_final_camera/optics-camera-native-result.json
2. FSPT-534_optics_final_camera/analytic-confidence.json
3. FSPT-534_optics_final_camera/reference-mask-hashes.json
4. FSPT-534_optics_final_camera/dof-motion-blur-comparison.json
5. FSPT-534_optics_final_camera/raw-temporal-originals.json
6. FSPT-534_optics_final_camera/terminal.json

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

**Negative control:** Use the accepted wrong-normal/absorption/TIR or incompatible shutter/topology negative fixtures; each must expose the intended optical/state error rather than a startup failure.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
