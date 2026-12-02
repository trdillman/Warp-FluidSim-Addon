# FSPT-188 — Qualify Live four-sample native-1080p appearance

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FD — Frontier, large, highest reasoning; deliberate pace |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Each frozen profile needs independent same-settings quality evidence; samples cannot be pooled across profiles. |
| Phase / milestones | P4 / P3, P4, M6 |
| Environment | WIN_GUI_GPU |
| Required baseline | True |
| Dependencies | [FSPT-180](FSPT-180.md), [FSPT-176](FSPT-176.md), [FSPT-181](FSPT-181.md), [FSPT-182](FSPT-182.md), [FSPT-183](FSPT-183.md), [FSPT-184](FSPT-184.md), [FSPT-171](FSPT-171.md), [FSPT-177](FSPT-177.md), [FSPT-178](FSPT-178.md), [FSPT-185](FSPT-185.md), [FSPT-123](FSPT-123.md), [FSPT-005](FSPT-005.md), [FSPT-028](FSPT-028.md) |
| Advisory effort | 60–180 setup/analysis; rendering reservation sized from measured cost |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Inputs

1. Exact source binding at a8e92f054f3e9202f733e5e3fe8cb110b3665323 or an explicitly rebound reviewed successor; no historical receipt promotion
2. Frozen fspt-p0-20261127-v1 contract and its canonical JSON SHA256; existing source ownership and runner policy
3. Exact profile live_native1080p_spp4 from the canonical JSON fixture
4. FSPT-180..056 immutable optical/reference/control bundles
5. Existing admitted native runner with adequate measured startup/execution/drain budget

## Files / inspected seams

1. PROPOSED:tests/acceptance/blender_fspt_optical_acceptance.py
2. tools/gate/fspt_contract.py
3. tests/render/fixtures/fspt_acceptance_contract_v1.json
4. tests/render/test_fspt_acceptance_contract.py

## Work steps

1. Bind profile live_native1080p_spp4: 1920×1080 internal/output, 4 spp per new image, seed 31, 12 total events including transmission, raw history/denoising off and no clamp/adaptation/upscaling.
2. Render the complete frozen required optical fixture suite using its pre-frozen converged references and masks; preserve source/route/runtime/settings per image.
3. Compute independent-seed 99% confidence bounds for ordinary/caustic NMAE, thin-feature precision/recall and all applicable temporal controls for this profile.
4. Retain raw linear outputs, originals, reference pairs and exact profile receipt; hand the quality result to the joint performance owner without a standalone realtime claim.

## Proven completion gate

1. Ordinary-liquid NMAE estimate+uncertainty <=0.10 and caustic NMAE <=0.20, each with half-width <=one quarter its tolerance.
2. Thin features >=2 pixels/contrast >=0.02 meet precision and recall lower bounds >=0.95 with one-pixel registration tolerance; nonfinite radiance count is zero.
3. All settings match the frozen profile and no required fixture/mask/visible species is missing; temporal residual <=0.02 after two new frames where applicable.
4. Live-state identity is real and distinct; quality alone does not certify 24-Hz freshness/overhead.

## Outputs

1. FSPT-188.live_native1080p_spp4.quality.json
2. FSPT-188.image-reference-manifest.json

## Evidence to submit

1. live_native1080p_spp4: all raw candidate images, converging references, masks and SHA256 manifest
2. live_native1080p_spp4: 99% confidence metrics and original captures
3. live_native1080p_spp4: exact command, complete terminal/lease/runtime receipt and declared presentation boundary

## Source requirements

1. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §7 Compatibility inventory and required product endpoints
2. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md Package 4
3. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03#material-and-scene-compatibility
4. docs/fspt/P0_ACCEPTANCE_CONTRACT.md §§4,6,7

## Shared resource locks

1. native:blender
2. native:gpu
3. native:owned-gui-window
4. native:windows-gpu
5. reader:frozen-optical-references

**Negative control:** Feed a missing fixture, reduced internal resolution, wrong spp, repeated prior-state pixels or a shifted/empty caustic mask; the profile evidence validator must reject.

**If the gate fails:** Retain the failed/blocked outcome and all originals; do not change the frozen fixture/profile/threshold. Trace the shared owner and a contrasting path, then repair and repeat only affected qualification. Required functionality stays open.

**Native cleanup mode:** `acquired`; use the ownership-specific runbook receipt.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
