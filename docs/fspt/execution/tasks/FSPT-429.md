# FSPT-429 — Canonical windows_x64 artifact and full source/dependency parity

[Execution runbook](../RUN_TASK.md) · [Current ledger](../ledger.json) · [Task index](../README.md)

| Field | Value |
| --- | --- |
| Recommended model | FB — Frontier, large, medium-to-high reasoning; balanced speed |
| Independent reviewer | FD — Frontier, large, highest reasoning; deliberate pace |
| Why this model | Package identity includes all Python, native, dependency and demo payloads, not a historical file count. |
| Phase / milestones | Exact candidate packaging and full product qualification / M7, P6 |
| Environment | HOST |
| Required baseline | True |
| Dependencies | [FSPT-427](FSPT-427.md), [FSPT-428](FSPT-428.md), [FSPT-426](FSPT-426.md) |
| Advisory effort | [45, 100] |

Current status comes from the remote ledger. This card defines the task; it does not claim completion.

## Exact instance

```json
{
  "platform": "windows_x64",
  "native_runtime_qualified_by_this_row": false
}
```

## Inputs

1. Accepted exact source/verifier and supported platform payload matrix; canonical builder’s observed interface.
2. Execute only this named instance: {"native_runtime_qualified_by_this_row": false, "platform": "windows_x64"}. Sibling instances have separate task IDs, evidence and verdicts.

## Files / inspected seams

1. tools/release/build_extension.py
2. tools/release/fetch_warp_wheels.py
3. tools/release/wheels.lock.json
4. fluidSim_warp_blender51/blender_manifest.toml
5. fluidSim_warp_blender51/pyproject.toml
6. fluidSim_warp_blender51/tests/test_release_identity.py
7. fluidSim_warp_blender51/tests/test_local_release_checks.py
8. docs/RELEASING.md

## Work steps

1. Bind the accepted exact source/verifier and the windows_x64 dependency/ABI/build inputs from the frozen platform support matrix.
2. Invoke the existing canonical extension builder for only windows_x64 using its observed supported arguments.
3. Hash this archive and every Python/native/wheel/shader/resource/demo payload; compare each against accepted source or its declared pinned build/dependency mapping.
4. Verify the complete current ten-demo payload and no stale/extra executable code, then record this archive’s actual size, build tools, redistribution obligations and normal-use compiler requirements.
5. Freeze this platform package identity for its later independent installed/runtime qualification; do not build or validate sibling platform packages in this instance.

## Proven completion gate

1. The windows_x64 package has a full immutable archive hash and complete byte/build-mapped parity with the accepted source and dependency payloads.
2. All current required product resources and ten demos are present; no stale or undeclared executable/native payload is included.
3. Actual size and ABI/build/license/dependency identities are recorded; normal installed use requires no development compiler and no implicit runtime upgrade.
4. This row establishes package/source parity only; its separate native installed platform gates remain required.

## Outputs

1. One independently reviewable result for this exact instance: Canonical windows_x64 artifact and full source/dependency parity.
2. The original artifacts named under Evidence, bound to this instance and candidate. The parent task owns the aggregate matrix or milestone result.

## Evidence to submit

1. windows_x64-package-build.json
2. windows_x64-archive-source-parity.json
3. windows_x64-dependency-abi-size.json
4. windows_x64-builder-output.txt

## Source requirements

1. docs/superpowers/plans/2026-12-01-fspt-remaining-work.md — Package 7
2. https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03 — Export and packaging contract; Production readiness
3. https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863 — C14; Release acceptance

## Shared resource locks

1. file:docs/RELEASING.md
2. file:fluidSim_warp_blender51/blender_manifest.toml
3. file:fluidSim_warp_blender51/pyproject.toml
4. file:fluidSim_warp_blender51/tests/test_local_release_checks.py
5. file:fluidSim_warp_blender51/tests/test_release_identity.py
6. file:tools/release/build_extension.py
7. file:tools/release/fetch_warp_wheels.py
8. file:tools/release/wheels.lock.json
9. package-writer

**Negative control:** Swap one Python/native file or omit a required demo in a copied windows_x64 archive; this platform’s parity verifier rejects it.

**If the gate fails:** Keep the failed attempt immutable, name the failed assertion and responsible owner, and block only dependent claims. Diagnose the demonstrated mechanism before one bounded repair; rerun affected gates on the changed identity. Do not lower thresholds or replace the retained failure with a later pass.

Claim before editing. Submit original hashed evidence using the runbook template. An independent reviewer accepts the bounded result. Preserve every failed attempt and exact source/package/runtime identity; no threshold change, automatic merge or release is authorized.
