# Ordinary GPU geometry, channels and evaluated fallback

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-036](../tasks/FSPT-036.md) | Freeze the ordinary-edit observation boundary | FD / FD | HOST | Yes | FSPT-001 |
| [FSPT-037](../tasks/FSPT-037.md) | Implement ordinary GPU eligibility without clearing uncertainty | FD / FD | HOST | Yes | FSPT-036 |
| [FSPT-038](../tasks/FSPT-038.md) | Freeze geometry channel and shading-data handoff | FD / FD | HOST | Yes | FSPT-036 |
| [FSPT-039](../tasks/FSPT-039.md) | Qualify ordinary activation and coalesced-edit fallback | FB / FD | WIN_GUI_GPU | Yes | FSPT-037, FSPT-005 |
| [FSPT-040](../tasks/FSPT-040.md) | Aggregate required output demand across consumers | FB / FD | HOST | Yes | FSPT-037 |
| [FSPT-041](../tasks/FSPT-041.md) | Capture evaluated normals and required attribute domains | FB / FD | HOST | Yes | FSPT-038 |
| [FSPT-042](../tasks/FSPT-042.md) | Produce fluid color, viscosity and display-color channels | FD / FD | HOST | Yes | FSPT-038 |
| [FSPT-043](../tasks/FSPT-043.md) | Separate connectivity, position and attribute revisions | FD / FD | HOST | Yes | FSPT-038 |
| [FSPT-044](../tasks/FSPT-044.md) | Preserve stateful surface evolution under demand gating | FD / FD | HOST | Yes | FSPT-040 |
| [FSPT-045](../tasks/FSPT-045.md) | Reserve bounded capture before optional materialization | FD / FD | HOST | Yes | FSPT-040 |
| [FSPT-046](../tasks/FSPT-046.md) | Produce owned geometric and shading normal channels | FD / FD | HOST | Yes | FSPT-038, FSPT-041 |
| [FSPT-047](../tasks/FSPT-047.md) | Preserve triangle material correspondence in device scenes | FB / FD | HOST | Yes | FSPT-038, FSPT-041 |
| [FSPT-048](../tasks/FSPT-048.md) | Join independent channels without clearing host quarantine | FD / FD | HOST | Yes | FSPT-040, FSPT-038 |
| [FSPT-049](../tasks/FSPT-049.md) | Qualify demand preservation on the real publication path | FB / FD | WIN_GPU | Yes | FSPT-044, FSPT-045, FSPT-005 |
| [FSPT-050](../tasks/FSPT-050.md) | Apply fluid transforms and reflected winding exactly once | FD / FD | HOST | Yes | FSPT-038, FSPT-046 |
| [FSPT-051](../tasks/FSPT-051.md) | Remove optional Waves host materialization without changing evolution | FD / FD | HOST | Yes | FSPT-044, FSPT-045, FSPT-038 |
| [FSPT-052](../tasks/FSPT-052.md) | Bind new channels to the final surface and Sheet Detail recipe | FB / FD | HOST | Yes | FSPT-044, FSPT-038 |
| [FSPT-053](../tasks/FSPT-053.md) | Validate complete device packets before scene acceptance | FD / FD | HOST | Yes | FSPT-046, FSPT-042, FSPT-047, FSPT-050, FSPT-043 |
| [FSPT-054](../tasks/FSPT-054.md) | Qualify transformed geometry and exact material mapping | FB / FD | WIN_GPU | Yes | FSPT-047, FSPT-050, FSPT-053, FSPT-005 |
| [FSPT-055](../tasks/FSPT-055.md) | Qualify Waves, Sheet Detail, normals and fluid attributes | FB / FD | WIN_GPU | Yes | 6; see card |
| [FSPT-056](../tasks/FSPT-056.md) | Invalidate route eligibility for unsupported semantics | FD / FD | HOST | Yes | FSPT-038, FSPT-053 |
| [FSPT-057](../tasks/FSPT-057.md) | Order source copies without waiting behind tracing | FD / FD | HOST | Yes | FSPT-045, FSPT-053 |
| [FSPT-058](../tasks/FSPT-058.md) | Qualify real modifier and attribute fallback transitions | FB / FD | WIN_GUI_GPU | Yes | FSPT-056, FSPT-039, FSPT-005 |
| [FSPT-059](../tasks/FSPT-059.md) | Qualify producer reuse after copy completion | FB / FD | WIN_GPU | Yes | FSPT-057, FSPT-005 |
| [FSPT-060](../tasks/FSPT-060.md) | Retain all renderer owners through the last reader | FD / FD | HOST | Yes | FSPT-046, FSPT-042, FSPT-047, FSPT-057 |
| [FSPT-061](../tasks/FSPT-061.md) | Quarantine failed copies, builds and retirement fences | FD / FD | HOST | Yes | FSPT-060, FSPT-048 |
| [FSPT-062](../tasks/FSPT-062.md) | Qualify two-slot capacity and native fault retirement | FB / FD | WIN_GPU | Yes | FSPT-060, FSPT-061, FSPT-005 |
| [FSPT-063](../tasks/FSPT-063.md) | Adjudicate ordinary GPU bridge readiness | FD / FD | REVIEW | Yes | 7; see card |
