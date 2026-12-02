# Final source gates and exact platform packages

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-423](../tasks/FSPT-423.md) | Freeze final product capability and supported-platform requirements | FD / FD | DOC | Yes | FSPT-001, FSPT-123, FSPT-192, FSPT-211 |
| [FSPT-424](../tasks/FSPT-424.md) | Wire mandatory native optics, export and joint results into the existing gate | FD / FD | HOST | Yes | FSPT-423, FSPT-315 |
| [FSPT-425](../tasks/FSPT-425.md) | Run the complete final-source host regression suite | MB / FD | HOST | Yes | 7; see card |
| [FSPT-426](../tasks/FSPT-426.md) | Run one complete normal production gate on the final source | FB / FD | WIN_GUI_GPU | Yes | 10; see card |
| [FSPT-427](../tasks/FSPT-427.md) | Independently verify native solver, cache and export preservation receipts | FD / FD | REVIEW | Yes | FSPT-426 |
| [FSPT-428](../tasks/FSPT-428.md) | Verify all ten demos reopen and execute their claimed features | MB / FD | REVIEW | Yes | FSPT-426 |
| [FSPT-429](../tasks/FSPT-429.md) | Canonical windows_x64 artifact and full source/dependency parity | FB / FD | HOST | Yes | FSPT-427, FSPT-428, FSPT-426 |
| [FSPT-430](../tasks/FSPT-430.md) | Canonical linux_x64 artifact and full source/dependency parity | FB / FD | HOST | Yes | FSPT-427, FSPT-428, FSPT-426 |
| [FSPT-431](../tasks/FSPT-431.md) | Review completed instance receipts: build canonical Windows/Linux packages and verify complete source parity | FB / FD | REVIEW | Yes | FSPT-427, FSPT-428, FSPT-426, FSPT-429, FSPT-430 |
