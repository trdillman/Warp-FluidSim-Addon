# Backend and display qualification; selected alternatives

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-081](../tasks/FSPT-081.md) | Freeze the conditional RTX product adapter boundary | FD / FD | DOC | Conditional | FSPT-038, FSPT-064 |
| [FSPT-082](../tasks/FSPT-082.md) | Bound pinned-host presentation transfers by display cadence | FB / FD | HOST | Yes | FSPT-076 |
| [FSPT-083](../tasks/FSPT-083.md) | Probe a supported shared-RGBA graphics boundary | FD / FD | WIN_GUI_GPU | Conditional | FSPT-001, FSPT-005 |
| [FSPT-084](../tasks/FSPT-084.md) | Implement the checked current-ABI RTX loader | FB / FD | HOST | Conditional | FSPT-081 |
| [FSPT-085](../tasks/FSPT-085.md) | Qualify the explicit pinned-host display transport | FB / FD | WIN_GUI_GPU | Yes | FSPT-082, FSPT-005 |
| [FSPT-086](../tasks/FSPT-086.md) | Implement the qualified shared-image ownership adapter | FD / FD | HOST | Conditional | FSPT-083, FSPT-075, FSPT-076 |
| [FSPT-087](../tasks/FSPT-087.md) | Integrate RTX geometry builds and qualified updates | FD / FD | HOST | Conditional | FSPT-084, FSPT-053, FSPT-064, FSPT-070 |
| [FSPT-088](../tasks/FSPT-088.md) | Own RTX shader tables and launch parameters through completion | FD / FD | HOST | Conditional | FSPT-084, FSPT-068, FSPT-075 |
| [FSPT-089](../tasks/FSPT-089.md) | Qualify shared-RGBA color, fences, resize and teardown | FB / FD | WIN_GUI_GPU | Conditional | FSPT-086, FSPT-085, FSPT-005 |
| [FSPT-090](../tasks/FSPT-090.md) | Connect bounded RTX tracing to the shared renderer contract | FD / FD | HOST | Conditional | FSPT-087, FSPT-088 |
| [FSPT-091](../tasks/FSPT-091.md) | Qualify RTX diagnostic parity and native resource lifetime | FB / FD | WIN_GPU | Conditional | FSPT-090, FSPT-005 |
| [FSPT-092](../tasks/FSPT-092.md) | Decide whether to retain the conditional RTX candidate | FD / FD | REVIEW | Conditional | FSPT-091 |
