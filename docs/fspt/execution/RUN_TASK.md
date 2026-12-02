# FSPT task execution

Execute one requested task or an explicitly requested range from the numbered catalogue. Each task is the smallest useful **independently reviewable outcome**, including its proof. A test run, commit, screenshot or documentation edit is not a separate completion milestone unless it establishes a distinct contract.

This runbook is harness neutral. Python 3.10+ and Git are enough for coordination. Existing project tools still run all product tests and native workflows. The coordination helper never starts Blender, acquires a GPU lease, runs task commands or selects a model.

## Authority and current baseline

- [Architecture roadmap](https://chatgpt.com/space/page_e736fb28ec2881918bc688878f62ab03) owns product scope and acceptance requirements.
- [Engineering and qualification tracker](https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863) remains the single milestone tracker. Its numbered-task section links this subordinate execution ledger.
- [Bridge design](https://chatgpt.com/space/page_bfe819484c448191951c75b707b2d507) owns publication, geometry, scheduling and lifetime behavior. Its older status narrative is historical.
- `docs/fspt/P0_ACCEPTANCE_CONTRACT.md` and `tests/render/fixtures/fspt_acceptance_contract_v1.json` are the frozen numeric contract.
- `catalogue.json` owns stable task definitions, dependencies, gates and model profiles. `ledger.json` owns only claims, submissions and independent task acceptance. The Page is an index and milestone rollup, not a second writable copy of per-task status.
- Product/source checkpoint `a8e92f054f3e9202f733e5e3fe8cb110b3665323` is the planning base. Historical installed product `c04202628c8729b15a7ae85fbaac8d47aa50a823` is a different candidate. Re-observe the actual worktree and loaded runtime before implementation or qualification.
- P0/M0 and the historical P1/M1 reference remain accepted within their original scopes. Already implemented diagnostics are inspected/reused, not rebuilt. The latest full source suite has 4,974 passes; that is not installed/native/production acceptance.
- Live exits, uninstall failure, KEY-001, continuous visible output, normal GPU-route coverage, production appearance/exports, joint performance and release qualification remain open.

## Where updates go

Repository: `trdillman/Warp-FluidSim-Addon`.

Coordination branch: `planning/fspt-task-queue-20261202`.

All task-state writes go to this branch through a normal fast-forward push. The helper fetches the newest ledger, validates the requested transition, creates a commit with an isolated temporary index and pushes it. A competing update makes the push fail; the helper rereads and reconciles rather than forcing. It never changes the checked-out branch, working files or user index.

Use an existing authenticated clone. To obtain the helper without touching a dirty checkout, fetch this branch and add it in an **unused** worktree directory. Read repository `AGENTS.md` and applicable nested instructions first. Keep implementation in a separate owned worktree based on the nominated product candidate; do not develop the product on the coordination branch.

```sh
git fetch origin planning/fspt-task-queue-20261202
git worktree add --detach ../fspt-task-queue origin/planning/fspt-task-queue-20261202
```

If the directory already exists, inspect it and choose another unused path. Do not reset, clean, stash or overwrite someone else's work. Ordinary Git authentication and `user.name`/`user.email` must already be configured. No new credential or model API key is needed.

Run the following from that worktree:

```sh
python tools/fspt_tasks.py ready
python tools/fspt_tasks.py show 1-5
python tools/fspt_tasks.py status
```

Read-only offline use is explicit: `python tools/fspt_tasks.py --offline show 1-5`. An offline snapshot cannot authorize a claim or advertise current readiness.

## Launch prompt for any harness

Replace only the selection and actor/session identifiers:

```text
Execute FSPT tasks 001–005 from docs/fspt/execution/RUN_TASK.md on
planning/fspt-task-queue-20261202 in trdillman/Warp-FluidSim-Addon.
Read the current remote catalogue and ledger. Work only on requested ready tasks,
one at a time in dependency order; do not expand the range or run prerequisites
outside it. Claim each task before editing, obey its model capability floor and
source/native ownership, run its exact gate using the existing project runners,
and submit original evidence. Do not self-accept. Report submitted, blocked and
not-started tasks separately, with exact candidate and durable evidence links.
Preserve historical proofs, the frozen contract and all failed attempts.
```

The task helper's `show` output is the detailed per-task prompt. A range selects tasks; it does not imply that all are ready or can run concurrently. An independent reviewer can review several small submissions in one session, but each task retains its own verdict and receipt.

When the harness supports independent subagents or fresh review sessions, dispatch a reviewer using the card's reviewer profile and original evidence. That reviewer can accept a finished task while the worker prepares other ready work. If the harness cannot provide an independent reviewer, submit the result and return an explicit review handoff; do not self-accept or ask Tyler to approve every routine task. Repository/runtime access and a safe execution environment are still necessary; a model label alone does not provide them.

## Claim before working

Use unique nonsecret actor and session labels. The full candidate SHA is the intended starting product/source revision, not automatically the coordination branch HEAD.

```sh
python tools/fspt_tasks.py claim 1 --actor codex-a --session session-20261202-a --candidate ACTUAL_FULL_SOURCE_SHA
```

Start work only after the remote claim is confirmed. A repeated identical claim by the same actor/session returns the existing attempt. A different owner, unaccepted predecessor or held resource lock blocks the claim. Claims do not expire into automatic takeover; an abandoned native process must never become permission to reuse its GPU reservation.

Task locks cover declared source areas and native execution. They coordinate participating harnesses; they cannot detect an unrelated editor or replace the real GPU broker. The executing agent must also honor repository ownership records and normal admission. Do not hold a task claim while another agent writes the same source area outside the system.

Some tasks have a condition. `ready` lists dependency-ready conditional tasks with **CONDITION RECORD REQUIRED**; that label is not permission to skip the condition. For `condition_type: evidence`, use `templates/condition-evidence.json`: `decision: SATISFIED`, the exact `condition`, and a durable `evidence_ref` to the accepted inventory or already selected mode. For `condition_type: authorization`, use `templates/condition-authorization.json`: `decision: APPROVED`, the exact `condition`, and the existing durable `owner_authorization_ref`. Pass either with `--condition-record path.json` when claiming. These records cite facts or existing authority; they cannot manufacture approval. Routine work and facts within already authorized scope need no new question. New backend adoption, runtime or quality changes and release still follow the existing owner's decision boundary.

For a matrix review with conditional children, also list the exact chosen child IDs in `selected_instances` in that condition record. Every selected child must already be ACCEPTED; its immutable submission becomes a bound prerequisite. A conditional matrix cannot claim an empty selected set. The final baseline review may use an empty set only when no optional route is claimed. The reviewer checks the selection against the actual capability/route decision; omission cannot erase a product claim.

## Work and prove the gate

1. Bind the task, catalogue definition, exact candidate, required input artifacts and accepted dependency receipts.
2. Inspect the named files and actual interfaces. New paths are marked `PROPOSED:`; external gateway/controller paths must come from their discovery task. Do not invent a missing API or silently add a new verification framework.
3. Implement the bounded deliverable and its meaningful positive, negative and preserved-behavior controls. For a bug, retain evidence that the regression reaches the original failure before the repair.
4. Run only the checks needed for the task's actual claim and required repository gates. Reuse passing unchanged evidence where its input hashes and scope still apply. Do not rerun the entire project for a harmless plan edit.
5. Save original output, logs, commands, exit results, source/package/runtime identity and hashes. For visible changes preserve original window captures, raw renders and an honest temporal coverage report. A screenshot does not prove speed or continuity.
6. Check every numbered gate assertion. Do not call a test-only result installed acceptance, a functional soak realtime proof, or a new candidate qualified by an old receipt.

Never reduce resolution, particle/triangle counts, material coverage, solver fidelity, optics, age limits or declared quality to get a pass. Keep the 250 ms publication-retention clock separate from state-ready-to-display freshness. Preserve solver/publication/cache/bake ownership and the removed ST-FLIP scope.

Native work uses the existing admitted runner, private profiles, loaded-build checks, storage hooks and bounded startup/execution/drain. One admitted GPU/GUI owner at a time. For a selected authenticated attachment task, delegated work must stay within the existing owner's scope and leave that owner's lease healthy and unchanged. No foreign process termination, global gate disablement, hidden fallback or unqualified runtime upgrade.

`WIN_HOST` means actual owned Windows process tests, even when no CUDA/Blender workload runs. Runtime ownership is governed by the card's `cleanup_mode`, independently of the environment label. In `process` mode, retire owned jobs/resources/private profiles and retain the launch/ownership evidence; no GPU lease is asserted. Gateway inert-job tests that exercise an acquisition or attachment reservation use their explicit `acquired` or `delegated` cleanup rules. For process-only tasks, `runtime.admission_artifact` refers to the owned launch authorization and containment record rather than a GPU-admission claim.

## Evidence package

Use a unique retained directory per task/attempt, such as the established owned external evidence root followed by `<task-id>/<attempt-id>/`. Keep bulky raw proofs outside the active source PR; commit only compact receipts and durable locators. Never publish secrets, tokens, raw credential-bearing broker descriptors or unrelated personal data.

Each task submission uses `templates/submission.json` and includes:

- Task and claim-attempt IDs, base and output candidate SHAs, actual model/harness and bounded claim.
- Actual command arrays or readable commands, working directory/interpreter in the attached manifest, original log, actual and expected exits.
- Exactly one result for every task gate, with an observed fact and links to original artifacts.
- Relative artifact paths, SHA-256 hashes and durable original locators. Every referenced file must exist and match locally at submission and independent review.
- Every required matrix-instance receipt where the card lists instances; an aggregate PASS cannot replace missing rows.
- Native runtime, loaded source/package identity, process incarnation, admission/sampling/cleanup receipts when applicable. `runtime.manifest_artifact` and `runtime.admission_artifact` name hashed original artifacts in the submission; `cleanup.evidence` lists hashed retirement receipts. The template paths are examples: add their real artifact entries for native work, and remove inapplicable runtime examples for source/document work.
- Deliberate negative-control result or the task's justified not-applicable reason; failed attempts and limitations remain retained.

`PASS` in a submission means the worker reports that the bounded task gate passed. It is **SUBMITTED**, not accepted or production-ready.

```sh
python tools/fspt_tasks.py submit 1 --actor codex-a --session session-20261202-a --record /absolute/path/submission.json --evidence-root /absolute/path/attempt
```

The helper checks gate coverage, hashes, candidate/attempt bindings, dependency receipts, required cleanup declarations and record structure. It does not establish that a declared runtime really executed, that an image is correct, or that an actor is independent. Those are review obligations, backed by the original evidence and repository access controls.

## Independent review and acceptance

A reviewer must use a different actor and fresh session, inspect the same immutable output candidate and original artifacts, and complete `templates/review.json`. For high-risk lifetime, optical, native, performance and release claims use the task's strongest reviewer profile. The implementer cannot accept their own task by changing a session label.

Accept only when every task gate is supported, relevant forbidden-state controls reached their intended fault, inputs and outputs match, cleanup succeeded where required, and no unresolved required finding remains. Review does not require another full runtime rerun when the existing evidence is sufficient; rerun only to resolve a concrete doubt or mandatory gate.

```sh
python tools/fspt_tasks.py review 1 --actor reviewer-b --session review-20261202-b --record /absolute/path/review.json --evidence-root /absolute/path/verified-originals
```

The reviewer must have the artifact bytes at the given root; a file URL alone is not a successful hash check. An accepted task unlocks only dependencies for its declared scope. Acceptance does not transfer to a changed product, package, verifier, runtime or contract without relevant equivalence/requalification evidence. The review record must explicitly verify dependency candidate compatibility.

For a failed gate or unavailable prerequisite, use `block` with `templates/blocked.json`. Its task, attempt and explicit base candidate must match the current claim. Native locks remain held unless mode-correct cleanup and original hashed cleanup evidence are provided. In acquired mode, owned jobs, lease and private profile must retire cleanly. In delegated mode, use `templates/delegated-cleanup.json`: settle delegated work and owned resources/listeners/profiles, preserve the healthy original lease and record that no owner release was attempted. This does not authorize retiring someone else's profile or lease. Source retirement requires `ownership_retired: true` plus hashed artifacts named in `ownership_evidence`. Preserve the failure evidence before retiring ownership. Once retired, an attempt cannot resume or reacquire its locks; obtain a new confirmed claim.

```sh
python tools/fspt_tasks.py block 1 --actor codex-a --session session-20261202-a --record /absolute/path/blocked.json --evidence-root /absolute/path/attempt
```

A rejected review becomes FAILED, retaining both submission and review. A new attempt can be claimed after the evidence-supported correction is identified. Nothing silently overwrites the historical attempt. Do not claim that repeated non-reproduction closes an unexplained incident.

## Status meanings

| State | Meaning |
| --- | --- |
| PLANNED | Defined work; readiness is computed from accepted prerequisites, conditions and resource availability. |
| CLAIMED | One named actor/session owns this attempt. No completion implied. |
| SUBMITTED | Worker supplied a structurally valid evidence package; independent acceptance is pending. |
| ACCEPTED | Independent review accepted this exact bounded candidate/claim. |
| BLOCKED | A named prerequisite, missing evidence or unsafe/unretired ownership prevents continuation. |
| FAILED | Independent review rejected the attempt; original receipts remain. |

The coordination branch does not grant authorization to merge product code, change policy, enable a backend, or release. Final technical acceptance and Tyler's integration/release decision remain separate.

## Extending or correcting the plan

Never renumber or reuse a published task ID. Add discovered work with new IDs and explicit dependencies. A task that still hides multiple independently rejectable features must be split before implementation. Inventory-dependent families and matrix rows require their own receipt IDs and explicit membership; no wildcard may silently exclude required functionality.

The plan owner must review changed task definitions and dependency edges. Do not edit a claimed/accepted task in place to make its gate easier; issue a successor task and preserve the old definition/evidence. If accepted evidence is invalidated, record the reason and block affected descendants before further acceptance. Direct ledger maintenance must use observed Git HEAD, a reviewable metadata-only diff and a normal fast-forward push; never force overwrite concurrent work.

At a meaningful milestone, update the existing Engineering Tracker with the accepted task IDs, immutable candidate and evidence links. Preserve P/M/LG milestone scope; task-count completion is not a product-readiness percentage.
