# Command and evidence interface

All commands run from the installed project root with Python 3.10 or newer. Paths
may be project-relative. Paths stored inside project manifests remain relative
when possible. Files outside the project use explicit absolute paths and must
remain available for resume/verification.

## Initialize and maintain state

```text
python .blender-delivery/bin/bdk.py init --goal "Intended artist outcome" --contract docs/product-contract.json
python .blender-delivery/bin/bdk.py plan
python .blender-delivery/bin/bdk.py update --role OA --progress "Observed result" --next "Exact remaining action" --evidence evidence/report.json --finding docs/findings.json --decision "Rationale"
python .blender-delivery/bin/bdk.py handoff
python .blender-delivery/bin/bdk.py resume
```

The product contract is authored after independent vision-first discovery.
`templates/contract.example.json` demonstrates the format. The eight baseline
categories require applicable or reasoned N/A dispositions. Every applicable
category needs a requirement and every requirement a public journey. Each journey
includes exact named `assertion_ids` as well as a human assertion. `delivery_scope`
is `pilot` for a bounded workflow demonstration and `release` for the whole defined
release surface. State the bounded scope explicitly in the contract's `scope`.

## Freeze the real candidate and validation inputs

```text
python .blender-delivery/bin/bdk.py freeze --candidate dist/addon.zip --inputs tests/installed_journey.py --output .agent/delivery/freeze-pilot.json
```

The manifest hashes candidate, contract and validation files. Existing manifests
are preserved. Changed files fail later verification. Use a new output filename
after a legitimate change and rerun affected proof. Include helper modules,
configuration, reference data or harness files that change acceptance semantics
in `--inputs`. A source commit alone cannot identify a dirty built archive.

## Collect results from the actual Blender run

Submit through the host adapter, install the candidate, run semantic assertions
and collect returned files. Keep `results.json`, `receipt.json`, logs and related
proof in one durable evidence directory. Result paths are confined to that
directory. Hash returned files after collection. The result format is

```json
{
  "contract_sha256": "<frozen contract SHA-256>",
  "candidate_sha256": "<frozen archive SHA-256>",
  "run": {
    "gate_job_id": "<actual job>",
    "node": "<assigned node>",
    "os": "<actual OS>",
    "gpu": "<actual device or CPU-only>",
    "blender": "<actual version/build>",
    "addon_module": "<actual loaded module path>",
    "installed_candidate_sha256": "<archive checked in runtime>",
    "receipt": {"path": "receipt.json", "sha256": "<receipt SHA-256>"}
  },
  "results": [{
    "id": "first-journey",
    "status": "PASS",
    "surface": "gui",
    "environment": "<exact contract environment>",
    "observed": "Concrete observed outcome with useful values",
    "assertion_ids": ["created_result", "restored_authored_state"],
    "evidence": [{"path": "receipt.json", "sha256": "<receipt SHA-256>"}]
  }]
}
```

The semantic receipt from Blender contains

```json
{
  "candidate_sha256": "<archive checked in runtime>",
  "surface": "gui",
  "environment": "<exact contract environment recorded in runtime>",
  "assertions": {
    "installed_candidate_identity": true,
    "created_result": true,
    "restored_authored_state": true
  }
}
```

The adapter must actually compare installed module contents with the frozen
archive to assert `installed_candidate_identity`. Every contract assertion ID must
appear in its result row and be true in the receipt. Empty or unrelated assertions
cannot cover a journey. Store failed assertions as false and preserve their outputs.
The receipt's actual surface and environment must match the journey. For a
contract spanning several runs, each result row can supply its own `run` object
with the same structure as the top-level default. Use separate receipts for each
surface or environment. This supports GUI, operator and headless journeys together
and environment matrices without attributing one execution to several platforms.
Reports may include additional diagnostic fields, dependency versions and detail.
Checks validate declarations and integrity. Agents must inspect the real logs,
screenshots and data to assess the claims and relevance of assertions.

```text
python .blender-delivery/bin/bdk.py verify --freeze .agent/delivery/freeze-pilot.json --results evidence/run/results.json
```

The success marker `COVERAGE_EVIDENCE_COMPLETE` applies to the frozen declared
journeys, environments and metadata. Intent completeness still needs discovery
review. A workflow pilot reports the tested scope and retained product limits.

## Qualify a release scope

Use a release contract covering the actual supported surface and environments.
Freeze it before running the release evidence. In `.blender-delivery/project.json`
configure the project's meaningful existing release checks as argument arrays

```json
{
  "schema_version": 1,
  "contract": "docs/product-contract.json",
  "acceptance": "docs/delivery-acceptance.json",
  "release_checks": [["python", "tools/run_production_gate.py", "--include-gui"]]
}
```

The command above illustrates configuration. Select the project's actual commands.
BDK executes them with the project as working directory and propagates nonzero
status. Empty commands cannot qualify a release. A frozen pilot contract cannot
qualify by changing a separate acceptance-mode declaration.

The acceptance file follows `templates/acceptance.example.json`. It records the
candidate and contract hashes, scope, accountable reviewer, intent review,
discovery and tutorial file receipts, and every finding disposition. Resolved
findings need evidence. Owner-accepted deviations need a recorded authorization
file. Out-of-scope findings need an honest rationale. Agent review determines
whether a disposition is legitimate. A hash checker cannot establish judgment.

```text
python .blender-delivery/bin/bdk.py qualify --freeze .agent/delivery/freeze-release.json --results evidence/release/results.json --output evidence/release/qualification.json
```

The success marker `DELIVERY_SCOPE_VERIFIED` applies to the named release scope.
It grants no merge or publication authority. Install this command as a required
step in the project's actual release/CI lane before artifact upload, using
`check=True` or the shell/CI's normal nonzero propagation. For example

```python
subprocess.run([
    sys.executable, ".blender-delivery/bin/bdk.py", "qualify",
    "--freeze", ".agent/delivery/freeze-release.json",
    "--results", "evidence/release/results.json"
], check=True)
# The project's existing upload step follows only after this returns successfully.
```

A local command can be bypassed by another publishing route. Enforceable release
integration requires every authorized upload lane to invoke this gate and to
preserve its nonzero status. Installing BDK adds project instruction routing and
portable checks. It cannot enforce an external publisher that ignores those checks.
