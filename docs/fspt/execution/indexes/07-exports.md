# Ten passes, color/alpha and exact-frame/sequence export

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-193](../tasks/FSPT-193.md) | Freeze ten-pass records, reductions and Blender channel mapping | FD / FD | HOST | Yes | FSPT-126, FSPT-127, FSPT-164, FSPT-001 |
| [FSPT-194](../tasks/FSPT-194.md) | Implement camera coverage Alpha, cutouts and film transparency | FD / FD | HOST | Yes | FSPT-193, FSPT-155, FSPT-139 |
| [FSPT-195](../tasks/FSPT-195.md) | Implement first-hit metric Depth and no-hit infinity | OF / FD | HOST | Yes | FSPT-193, FSPT-128 |
| [FSPT-196](../tasks/FSPT-196.md) | Implement first-hit world shading Normal without face-forward flipping | OF / FD | HOST | Yes | FSPT-193, FSPT-132, FSPT-156 |
| [FSPT-197](../tasks/FSPT-197.md) | Implement first-hit linear Albedo with textures and attributes | MB / FD | HOST | Yes | 7; see card |
| [FSPT-198](../tasks/FSPT-198.md) | Implement zero-scatter camera-visible Emission | FD / FD | HOST | Yes | FSPT-193, FSPT-163, FSPT-164 |
| [FSPT-199](../tasks/FSPT-199.md) | Implement zero-scatter primary-ray Environment | MB / FD | HOST | Yes | FSPT-193, FSPT-160, FSPT-164, FSPT-194 |
| [FSPT-200](../tasks/FSPT-200.md) | Implement exactly-one-event Direct radiance | FD / FD | HOST | Yes | FSPT-193, FSPT-165, FSPT-164, FSPT-198, FSPT-199 |
| [FSPT-201](../tasks/FSPT-201.md) | Implement two-or-more-event Indirect radiance | FD / FD | HOST | Yes | FSPT-193, FSPT-165, FSPT-164, FSPT-174, FSPT-200 |
| [FSPT-202](../tasks/FSPT-202.md) | Implement Transmission as a refractive subset diagnostic | FD / FD | HOST | Yes | FSPT-193, FSPT-170, FSPT-200, FSPT-201 |
| [FSPT-203](../tasks/FSPT-203.md) | Implement premultiplied Combined and prove the additive identity | FD / FD | HOST | Yes | 9; see card |
| [FSPT-204](../tasks/FSPT-204.md) | Roundtrip native 32-bit linear EXR and all named passes independently | FB / FD | WIN_GPU | Yes | FSPT-203, FSPT-192, FSPT-005 |
| [FSPT-205](../tasks/FSPT-205.md) | Roundtrip native 16-bit display PNG with straight alpha | FB / FD | WIN_GPU | Yes | FSPT-203, FSPT-192, FSPT-005 |
| [FSPT-206](../tasks/FSPT-206.md) | Prove exact-frame Final stills through the established render handoff | FB / FD | WIN_GPU | Yes | FSPT-203, FSPT-172, FSPT-179, FSPT-123, FSPT-005 |
| [FSPT-207](../tasks/FSPT-207.md) | Export and independently reopen a complete fresh-process 240-frame sequence | FB / FD | WIN_GPU | Yes | FSPT-204, FSPT-205, FSPT-206, FSPT-005 |
| [FSPT-208](../tasks/FSPT-208.md) | Prove sequence cancel and fresh-process resume without duplicates | FB / FD | WIN_GUI_GPU | Yes | FSPT-207, FSPT-005, FSPT-028 |
| [FSPT-209](../tasks/FSPT-209.md) | Reject failed sequence outputs and prove owned cleanup | FB / FD | WIN_GPU | Yes | FSPT-207, FSPT-208, FSPT-005 |
| [FSPT-210](../tasks/FSPT-210.md) | Regress authoritative cache and geometry export workflows | FB / FD | WIN_GPU | Yes | FSPT-173, FSPT-206, FSPT-209, FSPT-005 |
| [FSPT-211](../tasks/FSPT-211.md) | Close source export integration with independent pass and sequence review | FB / FD | REVIEW | Yes | 11; see card |
