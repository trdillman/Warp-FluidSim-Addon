# FSPT-184 — Qualify animated breakup, disocclusion and camera/edit transitions

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Temporal image quality must distinguish physical motion from stale or reconstructed history. |
| Phase / milestones | P4 / P3, P4, M6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-161](FSPT-161.md), [FSPT-128](FSPT-128.md), [FSPT-175](FSPT-175.md), [FSPT-129](FSPT-129.md), [FSPT-123](FSPT-123.md), [FSPT-005](FSPT-005.md), [FSPT-028](FSPT-028.md) |
| Advisory effort | 120–240 plus measured rendering time |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Existing owned certified native runner, private profile/extensions and storage hooks
4. FSPT-129 reference/mask/statistical adapters; immutable fixture recipe and independent seed groups

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tests/acceptance/blender_fspt_async_viewport_acceptance.py
3. tests/acceptance/blender_fspt_async_live_acceptance.py
4. tools/gate/fspt_contract.py

## Work steps

1. Freeze the animated pour/breakup, orbit/cut, moving-light and material-edit sequence with independent per-frame references and disocclusion masks.
2. Capture state-linked raw images and original same-window temporal evidence using the admitted GUI runner.
3. Compare each frame with its matched reference and measure residual after two newly rendered frames, separating retained draws from new images.
4. Check incompatible history is cleared on cuts/invalidating edits and topology births/deaths have no inferred vertex-index correspondence.

## Proven completion gate

1. History-induced excess disocclusion residual after two new frames <=0.02 reference-white luminance with the frozen uncertainty rule.
2. Cuts and incompatible edits clear stale history before the next new result; old images retain original identity.
3. Temporal evidence shows actual changing required fluid content, not only advancing counters or hidden raw arrays.

## Outputs

1. FSPT-184.temporal-proof-manifest.json
2. FSPT-184.original-state-linked-recording
3. FSPT-184.per-frame-reference-residuals.json

## Evidence to submit

1. Per-task fixture/generator/material/camera/light/mask SHA256 manifest
2. Per-task original Cycles converging pair, raw linear FSPT arrays/EXR and unedited screenshots
3. Per-task reference/candidate/control metrics with 99% intervals and terminal native/lease receipt

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §6 Exact optical and image error definitions

## Shared resource locks

1. native:blender
2. native:gpu
3. native:owned-gui-window
4. native:windows-gpu
5. writer:appearance-fixtures

**Negative control:** Repeat prior-frame pixels while counters advance, retain old material history through a cut or use remesh index interpolation; all must fail.

**If the gate fails:** Keep the named optical row OPEN/BLOCKED. Preserve all reference/candidate originals and failed controls. If reference convergence fails at 65536 spp, do not compare the candidate as passing; otherwise attribute the failed path to the shared owner and schedule only a bounded causal repair.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
