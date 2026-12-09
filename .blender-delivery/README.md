# Blender Delivery Kit

Blender Delivery Kit (BDK) is Tyler's private, project-local collection for turning
an add-on vision into requirements, working artist journeys, tutorials and checked
delivery evidence. Python 3.10 or newer runs the portable scripts. Blender jobs
require a configured host adapter as described in the registered reference.

## Use it in this project

Open a Codex chat in this project and describe what an artist should be able to
make, including the feel or quality you care about. For example, say

> Use bdk-delivery and bdk-auto. Act as Master Agent for this add-on. Understand my
> vision, derive its missing requirements and blind spots, and deliver the next
> complete artist journey. Write and execute the tutorial yourself in Blender.
> Maintain the shared state and tell me what I can try. Preserve existing holds.

For sustained work add `bdk-autonomous-loop`. To continue interrupted work say
"Resume this project's BDK workflow and finish the current outcome."

The installed project instructions route Blender development through this
collection automatically. Explicit invocation is also available. Restart or open
a new project chat after installation if the host has cached its skill inventory.
Agents use the package even when tools expose project-local skills only as files.

You provide the product intention and artistic feedback. Agents derive engineering
requirements, choose reversible implementation details, write tutorials, execute
tests, inspect real controls and preserve evidence. They should present useful
working journeys and concrete gaps. You do not calculate hashes or relay summaries
between MA and OA. The shared files support a single supervising agent, delegated
execution, or separate chats you explicitly request.

## Agent commands

Run these from the project root. The agent supplies project-specific content.

```text
python .blender-delivery/bin/bdk.py check-package
python .blender-delivery/bin/bdk.py collections
python .blender-delivery/bin/bdk.py init --goal "Artist's intended outcome"
python .blender-delivery/bin/bdk.py plan
python .blender-delivery/bin/bdk.py update --progress "Observed progress" --next "Exact next action"
python .blender-delivery/bin/bdk.py handoff
python .blender-delivery/bin/bdk.py resume
```

`init` creates `.blender-delivery/project.json` and `.agent/delivery/state.json`
without overwriting existing work. The agent derives and writes the product
contract at the configured location, defaulting to `docs/product-contract.json`.
The supplied contract format example is illustrative and must be adapted to the
actual product. State updates can attach `--evidence`, `--finding` and `--decision`.
Handoff binds the current shared state and evidence. Resume rejects stale or
tampered receipts and leaves the original files for diagnosis.

Follow the exact freeze, verification and qualification formats in
`references/evidence-interface.md`. `verify` checks declared journey coverage and
frozen evidence integrity. `qualify` also requires explicit release acceptance and
the project's configured release checks. Agents still review semantic completeness
and actual evidence content. Owner review, merge and publication authority retain
their project-specific conditions.

## Progress and completion

Expect an artist tutorial, exact tested candidate/environment, screenshots or other
appropriate proof, and dispositions for discovered omissions. "Ready to try" means
the stated journey has been exercised. Any full release claim must cover every
mandatory journey and supported environment in the product contract.

Shared state is durable work coordination. Active agents continue under the
owner's authorization. A stopped chat resumes when invoked. Scheduling recurring
execution requires separate owner authorization.

## Maintain the collection

Use `references/maintaining-collections.md` to add domain collections and references
without editing the core skills. Package upgrades must preserve locally modified
files and project state, with conflicts reported for deliberate resolution.
Collection source adaptations and provenance are recorded in `PROVENANCE.md`.
