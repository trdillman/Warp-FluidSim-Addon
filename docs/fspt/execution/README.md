# FSPT numbered execution catalogue

**648 independently claimable tasks** on `planning/fspt-task-queue-20261202`. The task definitions below start PLANNED; current claims, evidence and independent acceptance live in [ledger.json](ledger.json). Historical P0/M0 and bounded P1/M1 stay preserved.

[Run a task or range](RUN_TASK.md) · [Model profiles](MODEL_PROFILES.md) · [Canonical sources and scope](SOURCE_MAP.md) · [Machine-readable catalogue](catalogue.json) · [Engineering Tracker](https://chatgpt.com/space/page_fcaa1c84864081918959ec241a535863)

## Workstream ranges

| Task range | Workstream | Tasks | Required baseline | Native rows |
| --- | --- | ---: | ---: | ---: |
| FSPT-001–FSPT-035 | [Candidate binding, stability and visible Live recovery](indexes/01-recovery.md) | 35 | 35 | 14 |
| FSPT-036–FSPT-063 | [Ordinary GPU geometry, channels and evaluated fallback](indexes/02-gpu-bridge.md) | 28 | 28 | 7 |
| FSPT-064–FSPT-080 | [Persistent assets, traversal, refit and resource ownership](indexes/03-resources.md) | 17 | 17 | 3 |
| FSPT-081–FSPT-092 | [Backend and display qualification; selected alternatives](indexes/04-backend-display.md) | 12 | 2 | 4 |
| FSPT-093–FSPT-123 | [Solver-first scheduling and integrated Live workflows](indexes/05-scheduling.md) | 31 | 31 | 18 |
| FSPT-124–FSPT-192 | [Production materials, lighting, liquid optics and cameras](indexes/06-appearance.md) | 69 | 69 | 18 |
| FSPT-193–FSPT-211 | [Ten passes, color/alpha and exact-frame/sequence export](indexes/07-exports.md) | 19 | 19 | 7 |
| FSPT-212–FSPT-213 | [Optional measured rendering research](indexes/08-research.md) | 2 | 0 | 0 |
| FSPT-214–FSPT-288 | [Conditional authenticated gateway and native transport work](indexes/09-gateway.md) | 75 | 0 | 18 |
| FSPT-289–FSPT-422 | [Frozen fixtures, references and joint performance matrix](indexes/10-performance.md) | 134 | 134 | 109 |
| FSPT-423–FSPT-431 | [Final source gates and exact platform packages](indexes/11-source-package.md) | 9 | 9 | 1 |
| FSPT-432–FSPT-535 | [Fresh Windows installed qualification](indexes/12-windows.md) | 104 | 104 | 102 |
| FSPT-536–FSPT-639 | [Fresh Linux installed qualification](indexes/13-linux.md) | 104 | 104 | 102 |
| FSPT-640–FSPT-648 | [Independent reviews, restorable evidence and technical decision](indexes/14-final-review.md) | 9 | 8 | 0 |

Task numbers identify work; dependencies determine execution order. A requested range grants no permission to skip prerequisites, steal a source/native owner, run GPU jobs concurrently or promote a worker submission to acceptance.

## Start

```sh
python tools/fspt_tasks.py ready
python tools/fspt_tasks.py show 1-5
python tools/fspt_tasks.py status
```

Use an authenticated clone and the isolated worktree instructions in the runbook. Each card includes a model recommendation, dependencies, exact scope/files, steps, numbered assertions, negative control and original evidence requirements. Matrix rows have separate IDs; their parent review task only reconciles accepted receipts and launches no duplicate runtime run.

## State and proof

`PLANNED → CLAIMED → SUBMITTED → ACCEPTED` is the normal path. `BLOCKED` and `FAILED` retain named reasons and prior attempts. Only independent acceptance unlocks descendants. Native task locks supplement the existing broker; they never replace real admission or contamination checks. All native cleanup is mode-specific, including preservation of the original owner lease for attachment.

## Reading the model codes

| Code | Recommended capability |
| --- | --- |
| FD | Frontier, large, highest reasoning; deliberate pace |
| FB | Frontier, large, medium-to-high reasoning; balanced speed |
| MB | Frontier, medium, high reasoning; faster bounded implementation |
| OF | Open-weight, fast, high reasoning; calibrated narrow coding |
| OR | Open-weight, economical, low-to-medium reasoning; latency tolerant |
| VR | Vision-capable frontier, medium/large, high reasoning |

These are capability recommendations, not vendor version claims. Record the actual available model, reasoning setting and harness. Product completion depends on the frozen gates; task counts are not a readiness percentage.
