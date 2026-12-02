# Solver-first scheduling and integrated Live workflows

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-093](../tasks/FSPT-093.md) | Add solver-deadline-aware renderer admission | FD / FD | HOST | Yes | FSPT-045, FSPT-075 |
| [FSPT-094](../tasks/FSPT-094.md) | Suppress only duplicate replacement preview drawing | FB / FD | HOST | Yes | FSPT-040, FSPT-056 |
| [FSPT-095](../tasks/FSPT-095.md) | Split tracing into bounded quanta without changing samples | FD / FD | HOST | Yes | FSPT-076, FSPT-093 |
| [FSPT-096](../tasks/FSPT-096.md) | Budget indivisible copy and acceleration work separately | FD / FD | HOST | Yes | FSPT-057, FSPT-075, FSPT-093 |
| [FSPT-097](../tasks/FSPT-097.md) | Coalesce pending states while completing useful work | FD / FD | HOST | Yes | FSPT-056, FSPT-093, FSPT-095, FSPT-096 |
| [FSPT-098](../tasks/FSPT-098.md) | Share assets and fairly arbitrate multiple views and scenes | FD / FD | HOST | Yes | FSPT-066, FSPT-075, FSPT-097 |
| [FSPT-099](../tasks/FSPT-099.md) | Retire inactive consumers and eliminate recurring idle work | FB / FD | HOST | Yes | FSPT-040, FSPT-060, FSPT-098 |
| [FSPT-100](../tasks/FSPT-100.md) | Keep paused refinement histories independent per view | FB / FD | HOST | Yes | FSPT-071, FSPT-076, FSPT-098 |
| [FSPT-101](../tasks/FSPT-101.md) | Extend exact Final handoff to persistent assets and channels | FD / FD | HOST | Yes | FSPT-060, FSPT-063, FSPT-080, FSPT-098 |
| [FSPT-102](../tasks/FSPT-102.md) | Preserve ownership through Final cancellation and failure | FD / FD | HOST | Yes | FSPT-061, FSPT-095, FSPT-101 |
| [FSPT-103](../tasks/FSPT-103.md) | Validate expanded completion identity before presentation | FD / FD | HOST | Yes | FSPT-056, FSPT-066, FSPT-097, FSPT-100 |
| [FSPT-104](../tasks/FSPT-104.md) | Keep Blender capture on its owning context | MB / FD | HOST | Yes | FSPT-038, FSPT-101, FSPT-103 |
| [FSPT-105](../tasks/FSPT-105.md) | Qualify reset and reused frames with delayed readers | FB / FD | WIN_GUI_GPU | Yes | 6; see card |
| [FSPT-106](../tasks/FSPT-106.md) | Qualify LIVE and validated-CACHE source transitions | FB / FD | WIN_GUI_GPU | Yes | 6; see card |
| [FSPT-107](../tasks/FSPT-107.md) | Qualify native multiview sharing and fair service | FB / FD | WIN_GUI_GPU | Yes | 7; see card |
| [FSPT-108](../tasks/FSPT-108.md) | Qualify cancel and fault responsiveness on bounded work | FB / FD | WIN_GUI_GPU | Yes | 8; see card |
| [FSPT-109](../tasks/FSPT-109.md) | Qualify undo and redo across GPU scene revisions | FB / FD | WIN_GUI_GPU | Yes | 6; see card |
| [FSPT-110](../tasks/FSPT-110.md) | Qualify deletion and replacement of a surface owner | FB / FD | WIN_GUI_GPU | Yes | 6; see card |
| [FSPT-111](../tasks/FSPT-111.md) | Qualify scene switching with queued renderer work | FB / FD | WIN_GUI_GPU | Yes | FSPT-098, FSPT-103, FSPT-033, FSPT-028, FSPT-005 |
| [FSPT-112](../tasks/FSPT-112.md) | Qualify admitted-domain replacement and failed cutover | FB / FD | WIN_GUI_GPU | Yes | FSPT-048, FSPT-103, FSPT-033, FSPT-028, FSPT-005 |
| [FSPT-113](../tasks/FSPT-113.md) | Qualify switching render engines with retained work | FB / FD | WIN_GUI_GPU | Yes | 7; see card |
| [FSPT-114](../tasks/FSPT-114.md) | Qualify device selection and unavailable-device refusal | FB / FD | WIN_GUI_GPU | Yes | 6; see card |
| [FSPT-115](../tasks/FSPT-115.md) | Qualify exact Final rendering during viewport contention | FB / FD | WIN_GUI_GPU | Yes | FSPT-101, FSPT-102, FSPT-104, FSPT-107, FSPT-005 |
| [FSPT-116](../tasks/FSPT-116.md) | Qualify viewport resize across retained image readers | FB / FD | WIN_GUI_GPU | Yes | 7; see card |
| [FSPT-117](../tasks/FSPT-117.md) | Qualify idle suppression and per-view preview ownership | FB / FD | WIN_GUI_GPU | Yes | FSPT-099, FSPT-094, FSPT-107, FSPT-005 |
| [FSPT-118](../tasks/FSPT-118.md) | Qualify the combined fifty-cycle lifecycle stress | FB / FD | WIN_GUI_GPU | Yes | 13; see card |
| [FSPT-119](../tasks/FSPT-119.md) | Qualify 240 changing states on the ordinary integrated route | FB / FD | WIN_GUI_GPU | Yes | 10; see card |
| [FSPT-120](../tasks/FSPT-120.md) | Qualify solver and authoritative-output preservation | FB / FD | WIN_GPU | Yes | 6; see card |
| [FSPT-121](../tasks/FSPT-121.md) | Qualify save/reopen with retired renderer resources | FB / FD | WIN_GUI_GPU | Yes | FSPT-099, FSPT-103, FSPT-104, FSPT-118, FSPT-005 |
| [FSPT-122](../tasks/FSPT-122.md) | Qualify a ten-minute integrated Live functional soak | FB / FD | WIN_GUI_GPU | Yes | FSPT-119, FSPT-031, FSPT-028, FSPT-005 |
| [FSPT-123](../tasks/FSPT-123.md) | Integrate and independently accept the core route | FD / FD | REVIEW | Yes | 9; see card |
