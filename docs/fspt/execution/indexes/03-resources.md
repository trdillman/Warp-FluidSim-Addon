# Persistent assets, traversal, refit and resource ownership

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-064](../tasks/FSPT-064.md) | Freeze per-asset query and update semantics | FD / FD | HOST | Yes | FSPT-038, FSPT-043 |
| [FSPT-065](../tasks/FSPT-065.md) | Extend the independent flat-oracle tie corpus | MB / FD | HOST | Yes | FSPT-064 |
| [FSPT-066](../tasks/FSPT-066.md) | Represent persistent static and fluid asset records | FB / FD | HOST | Yes | FSPT-064 |
| [FSPT-067](../tasks/FSPT-067.md) | Implement per-asset nearest-hit traversal with exact tie parity | FD / FD | HOST | Yes | FSPT-065, FSPT-066 |
| [FSPT-068](../tasks/FSPT-068.md) | Map per-asset hits to global shading data | MB / FD | HOST | Yes | FSPT-066, FSPT-047 |
| [FSPT-069](../tasks/FSPT-069.md) | Classify refit eligibility for the locked Warp runtime | FD / FD | HOST | Yes | FSPT-043, FSPT-064, FSPT-066 |
| [FSPT-070](../tasks/FSPT-070.md) | Make refit and rebuild transactional with old readers | FD / FD | HOST | Yes | FSPT-060, FSPT-066, FSPT-069 |
| [FSPT-071](../tasks/FSPT-071.md) | Preserve geometry reuse under camera and shading edits | FB / FD | HOST | Yes | FSPT-066, FSPT-068 |
| [FSPT-072](../tasks/FSPT-072.md) | Update instance transforms without rebuilding unchanged geometry | FB / FD | HOST | Yes | FSPT-050, FSPT-064, FSPT-066, FSPT-070 |
| [FSPT-073](../tasks/FSPT-073.md) | Remove authoritative empty and retired assets from queries | MB / FD | HOST | Yes | FSPT-066, FSPT-070 |
| [FSPT-074](../tasks/FSPT-074.md) | Bound per-asset growth, shrink and active ranges | MB / FD | HOST | Yes | FSPT-066, FSPT-070 |
| [FSPT-075](../tasks/FSPT-075.md) | Account for acceleration, scratch and shading capacity | FD / FD | HOST | Yes | FSPT-060, FSPT-066, FSPT-070 |
| [FSPT-076](../tasks/FSPT-076.md) | Reuse bounded image and history storage across quanta | FB / FD | HOST | Yes | FSPT-075 |
| [FSPT-077](../tasks/FSPT-077.md) | Qualify native per-asset nearest-hit and tie parity | FB / FD | WIN_GPU | Yes | 7; see card |
| [FSPT-078](../tasks/FSPT-078.md) | Qualify native refit equivalence and total update cost | FB / FD | WIN_GPU | Yes | FSPT-069, FSPT-070, FSPT-077, FSPT-005 |
| [FSPT-079](../tasks/FSPT-079.md) | Qualify persistent resource accounting under saturation | FB / FD | WIN_GPU | Yes | FSPT-075, FSPT-076, FSPT-077, FSPT-078, FSPT-005 |
| [FSPT-080](../tasks/FSPT-080.md) | Adjudicate persistent-resource and refit adoption | FD / FD | REVIEW | Yes | FSPT-071, FSPT-077, FSPT-078, FSPT-079 |
