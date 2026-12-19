# Blender product contract and delivery

## FluidSim integration

Canonical release qualification command:
`python tools/gate/qualify_product_release.py --results <journey-results.json> --contract-sha256 <frozen-contract-hash> --candidate-sha256 <frozen-package-hash>`.
It rejects incomplete journey evidence before invoking the existing full production
gate. The legacy production gate exercises current source: package/source
equivalence still requires installed-candidate evidence before a release claim.
Results must include contract_sha256 and candidate_sha256, and each row must
match the journey environment and surface. See the reusable checker control tests
for an executable format example. The wrapper's source gate is an additional
gate. It grants no merge/publish permission and retains owner holds. The initial
`docs/product-contract.json` records the applicable baseline and remains unqualified;
map its journeys to existing acceptance adapters and refine domain requirements
before claiming full coverage. The omission-control pilot lives at
`tests/acceptance/blender_delivery_omission_controls.py` and runs via the gate pool
test adapter, automatic routing, `gpu=any`, Blender 5.2, bounded 300 seconds.
Its structural UI check does not qualify GUI discoverability, layout or undo.
The vendored `tools/gate/check_blender_contract.py` is copied from the reusable
project-verification skill; update both together when adapting its schema.

Use this profile when designing, implementing or qualifying a Blender add-on.
Keep one versioned contract in the project, shared directly by MA and OA; do not
make the owner relay summaries. Reuse existing gates, inventories and test adapters.

## Discover before decomposing

Translate the owner's goal into actor, starting state, public steps and observable
outcome. For each journey ask whether a user can discover, configure, execute,
inspect, revise, undo where applicable, save/reopen, and recover. Trace required
dependencies across components. Record each obligation as explicit, derived
(include rationale), or host-required. Record exclusions and assumptions. Make
reversible engineering decisions autonomously; escalate only material product
tradeoffs or missing authority. Do not infer scope merely from this checklist.

Evaluate these baseline categories, each as applicable or reasoned N/A:
installation, authoring, host-integration, usability, long-operations,
data-integrity, correctness-performance, delivery. Add domain-specific obligations
(e.g. simulation conservation/reference cases, cache invalidation, seed semantics).
Do not turn an N/A into a way to omit a promised capability.

For each applicable category name requirements, an accountable owner, a public
journey, assertion, checking command, required environment and evidence. UI claims
require GUI evidence; RNA existence and intercepted draw calls only establish
structural exposure. Test editor/mode/selection context, scaling/discoverability,
disabled explanations and errors according to risk. Save/reopen requires checking
state after reopening; FINISHED/exit 0 is not an output assertion.

## Shared execution

MA owns intent coverage, decisions, scope and the current evidence ledger. OA owns
integration, dependencies and working user journeys; implementation lanes own
bounded components. Acceptance review uses the original vision and package,
attempts unfamiliar states, and reports intent coverage separately from artifact
correctness. A reviewer does not repair its own findings. Owner artistic acceptance
remains separate. No new universal mandatory reviewer gate is implied for small edits.

Milestones are complete user journeys, not component counts. Start with a thin
install/create/edit/save/reopen slice, then expand. Demos representing advertised
capabilities must be reconstructible through declared user tools plus declared
assets and ordinary Blender operations. Define exact structural equality versus
numerical/visual tolerance; private developer shortcuts do not establish authoring.

## Executable enforcement

Maintain `product-contract.json` and `journey-results.json` using the interface in
`scripts/check_blender_contract.py`. Supply independently captured contract and
candidate SHA-256 pins. This adjunct checks coverage and evidence integrity;
use the existing `check_evidence.py` for full run/environment/control receipts.
Neither checker proves semantic completeness, usability, or trustworthy authorship.
Keep acceptance tests/pins outside candidate write scope where independence matters.

At changes run affected checks; at integration install the candidate and run critical
journeys; scheduled runs widen compatibility/lifecycle coverage; at release freeze
the artifact and run all mandatory checks. Wire the check command into existing CI
or release entry points. Missing, skipped, stale or blocked mandatory evidence fails
closed. Contract changes require rationale and requalification of affected evidence.
No publishing authority is granted by a passing gate.

Before trusting a new adapter run positive and meaningful negative controls: remove
a required UI route, break a saved property, and return success without the promised
effect. Assert specific behavioral failure, not an unrelated crash. Also test omitted
requirements/results, duplicate IDs, unjustified N/A, wrong hashes and headless
evidence offered for GUI claims. Preserve candidate failures as findings, rather
than relabeling them passes. Route Blender jobs automatically through blender-gate;
declare requirements/session/kill time and retain node, OS/GPU, Blender/Warp and
package identity. Do not substitute a teaching fixture for the target pilot.
