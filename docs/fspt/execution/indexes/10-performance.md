# Frozen fixtures, references and joint performance matrix

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-289](../tasks/FSPT-289.md) | Freeze the complete workload/profile/route qualification matrix | FD / FD | DOC | Yes | FSPT-001, FSPT-005 |
| [FSPT-290](../tasks/FSPT-290.md) | Freeze the 250000-triangle fixed fixture | MB / FD | HOST | Yes | FSPT-289 |
| [FSPT-291](../tasks/FSPT-291.md) | Freeze the 1000000-triangle fixed fixture | MB / FD | HOST | Yes | FSPT-289 |
| [FSPT-292](../tasks/FSPT-292.md) | Freeze the 4000000-triangle fixed fixture | MB / FD | HOST | Yes | FSPT-289 |
| [FSPT-293](../tasks/FSPT-293.md) | Freeze the 100000-particle authored Live fixture | FB / FD | WIN_GPU | Yes | FSPT-289, FSPT-123 |
| [FSPT-294](../tasks/FSPT-294.md) | Freeze the 500000-particle authored Live fixture | FB / FD | WIN_GPU | Yes | FSPT-289, FSPT-123 |
| [FSPT-295](../tasks/FSPT-295.md) | Freeze the 1000000-particle authored Live fixture | FB / FD | WIN_GPU | Yes | FSPT-289, FSPT-123 |
| [FSPT-296](../tasks/FSPT-296.md) | Independent references/masks for unmodified primary authored Dam Break | FB / FD | WIN_GPU | Yes | FSPT-289, FSPT-192 |
| [FSPT-297](../tasks/FSPT-297.md) | Implement matched A/B/C/D demand and workload adapters | FD / FD | HOST | Yes | FSPT-289, FSPT-123 |
| [FSPT-298](../tasks/FSPT-298.md) | Review completed instance receipts: create and freeze fixed-surface tier fixtures | FB / FD | REVIEW | Yes | FSPT-289, FSPT-290, FSPT-291, FSPT-292 |
| [FSPT-299](../tasks/FSPT-299.md) | Review completed instance receipts: create and freeze authored Live particle-tier fixtures | FB / FD | REVIEW | Yes | FSPT-289, FSPT-123, FSPT-293, FSPT-294, FSPT-295 |
| [FSPT-300](../tasks/FSPT-300.md) | Validated cache from the frozen 100000-particle authored fixture; record actual mesh complexity | FB / FD | WIN_GPU | Yes | FSPT-293, FSPT-211 |
| [FSPT-301](../tasks/FSPT-301.md) | Validated cache from the frozen 500000-particle authored fixture; record actual mesh complexity | FB / FD | WIN_GPU | Yes | FSPT-294, FSPT-211 |
| [FSPT-302](../tasks/FSPT-302.md) | Validated cache from the frozen 1000000-particle authored fixture; record actual mesh complexity | FB / FD | WIN_GPU | Yes | FSPT-295, FSPT-211 |
| [FSPT-303](../tasks/FSPT-303.md) | Independent references/masks for FIXED tier 250000 | FB / FD | WIN_GPU | Yes | FSPT-290, FSPT-192 |
| [FSPT-304](../tasks/FSPT-304.md) | Independent references/masks for FIXED tier 1000000 | FB / FD | WIN_GPU | Yes | FSPT-291, FSPT-192 |
| [FSPT-305](../tasks/FSPT-305.md) | Independent references/masks for FIXED tier 4000000 | FB / FD | WIN_GPU | Yes | FSPT-292, FSPT-192 |
| [FSPT-306](../tasks/FSPT-306.md) | Independent references/masks for LIVE tier 100000 | FB / FD | WIN_GPU | Yes | FSPT-293, FSPT-192 |
| [FSPT-307](../tasks/FSPT-307.md) | Independent references/masks for LIVE tier 500000 | FB / FD | WIN_GPU | Yes | FSPT-294, FSPT-192 |
| [FSPT-308](../tasks/FSPT-308.md) | Independent references/masks for LIVE tier 1000000 | FB / FD | WIN_GPU | Yes | FSPT-295, FSPT-192 |
| [FSPT-309](../tasks/FSPT-309.md) | Implement completed-state, image and presentation clock binding | FD / FD | HOST | Yes | FSPT-297, FSPT-018, FSPT-033 |
| [FSPT-310](../tasks/FSPT-310.md) | Instrument combined VRAM and bounded work without omissions | FB / FD | HOST | Yes | FSPT-297, FSPT-123 |
| [FSPT-311](../tasks/FSPT-311.md) | Review completed instance receipts: freeze independently validated animated-cache workloads | FB / FD | REVIEW | Yes | FSPT-299, FSPT-211, FSPT-300, FSPT-301, FSPT-302 |
| [FSPT-312](../tasks/FSPT-312.md) | Independent references/masks for ANIMATED_CACHE tier 100000 | FB / FD | WIN_GPU | Yes | FSPT-300, FSPT-192 |
| [FSPT-313](../tasks/FSPT-313.md) | Independent references/masks for ANIMATED_CACHE tier 500000 | FB / FD | WIN_GPU | Yes | FSPT-301, FSPT-192 |
| [FSPT-314](../tasks/FSPT-314.md) | Independent references/masks for ANIMATED_CACHE tier 1000000 | FB / FD | WIN_GPU | Yes | FSPT-302, FSPT-192 |
| [FSPT-315](../tasks/FSPT-315.md) | Extend executable contract rejection controls for real trial records | MB / FD | HOST | Yes | FSPT-297, FSPT-309, FSPT-310 |
| [FSPT-316](../tasks/FSPT-316.md) | Review completed instance receipts: generate and freeze workload-matched reference and mask evidence | FB / FD | REVIEW | Yes | 14; see card |
| [FSPT-317](../tasks/FSPT-317.md) | Independently freeze the measurement harness and runtime plan | FD / FD | REVIEW | Yes | 10; see card |
| [FSPT-318](../tasks/FSPT-318.md) | Verify the established solver release budget remains unchanged | MB / FD | HOST | Yes | FSPT-001, FSPT-315 |
| [FSPT-319](../tasks/FSPT-319.md) | FIXED 250,000 triangles, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-290, FSPT-303 |
| [FSPT-320](../tasks/FSPT-320.md) | FIXED 250,000 triangles, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-290, FSPT-303 |
| [FSPT-321](../tasks/FSPT-321.md) | FIXED 250,000 triangles, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-290, FSPT-303 |
| [FSPT-322](../tasks/FSPT-322.md) | FIXED 1,000,000 triangles, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-291, FSPT-304 |
| [FSPT-323](../tasks/FSPT-323.md) | FIXED 1,000,000 triangles, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-291, FSPT-304 |
| [FSPT-324](../tasks/FSPT-324.md) | FIXED 1,000,000 triangles, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-291, FSPT-304 |
| [FSPT-325](../tasks/FSPT-325.md) | FIXED 4,000,000 triangles, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-292, FSPT-305 |
| [FSPT-326](../tasks/FSPT-326.md) | FIXED 4,000,000 triangles, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-292, FSPT-305 |
| [FSPT-327](../tasks/FSPT-327.md) | FIXED 4,000,000 triangles, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-292, FSPT-305 |
| [FSPT-328](../tasks/FSPT-328.md) | ANIMATED_CACHE 100,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-300, FSPT-312 |
| [FSPT-329](../tasks/FSPT-329.md) | ANIMATED_CACHE 100,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-300, FSPT-312 |
| [FSPT-330](../tasks/FSPT-330.md) | ANIMATED_CACHE 100,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-300, FSPT-312 |
| [FSPT-331](../tasks/FSPT-331.md) | ANIMATED_CACHE 500,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-301, FSPT-313 |
| [FSPT-332](../tasks/FSPT-332.md) | ANIMATED_CACHE 500,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-301, FSPT-313 |
| [FSPT-333](../tasks/FSPT-333.md) | ANIMATED_CACHE 500,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-301, FSPT-313 |
| [FSPT-334](../tasks/FSPT-334.md) | ANIMATED_CACHE 1,000,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-302, FSPT-314 |
| [FSPT-335](../tasks/FSPT-335.md) | ANIMATED_CACHE 1,000,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-302, FSPT-314 |
| [FSPT-336](../tasks/FSPT-336.md) | ANIMATED_CACHE 1,000,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-302, FSPT-314 |
| [FSPT-337](../tasks/FSPT-337.md) | LIVE 100,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-293, FSPT-306 |
| [FSPT-338](../tasks/FSPT-338.md) | LIVE 100,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-293, FSPT-306 |
| [FSPT-339](../tasks/FSPT-339.md) | LIVE 100,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-293, FSPT-306 |
| [FSPT-340](../tasks/FSPT-340.md) | LIVE 500,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-294, FSPT-307 |
| [FSPT-341](../tasks/FSPT-341.md) | LIVE 500,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-294, FSPT-307 |
| [FSPT-342](../tasks/FSPT-342.md) | LIVE 500,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-294, FSPT-307 |
| [FSPT-343](../tasks/FSPT-343.md) | LIVE 1,000,000 initial-particle origin, live_native1080p_spp1; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-295, FSPT-308 |
| [FSPT-344](../tasks/FSPT-344.md) | LIVE 1,000,000 initial-particle origin, live_native1080p_spp2; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-295, FSPT-308 |
| [FSPT-345](../tasks/FSPT-345.md) | LIVE 1,000,000 initial-particle origin, live_native1080p_spp4; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-295, FSPT-308 |
| [FSPT-346](../tasks/FSPT-346.md) | LIVE authored 24-Hz Dam Break, live_native1080p_spp1; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-289, FSPT-296 |
| [FSPT-347](../tasks/FSPT-347.md) | LIVE authored 24-Hz Dam Break, live_native1080p_spp2; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-289, FSPT-296 |
| [FSPT-348](../tasks/FSPT-348.md) | LIVE authored 24-Hz Dam Break, live_native1080p_spp4; one complete independent balanced-trial set plus same-profile ≥600-second soak | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-289, FSPT-296 |
| [FSPT-349](../tasks/FSPT-349.md) | Actual scheduler and interaction: FIXED, 1 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-350](../tasks/FSPT-350.md) | Actual scheduler and interaction: FIXED, 1 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-351](../tasks/FSPT-351.md) | Actual scheduler and interaction: FIXED, 1 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-352](../tasks/FSPT-352.md) | Actual scheduler and interaction: FIXED, 1 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-353](../tasks/FSPT-353.md) | Actual scheduler and interaction: FIXED, 1 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-354](../tasks/FSPT-354.md) | Actual scheduler and interaction: FIXED, 2 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-355](../tasks/FSPT-355.md) | Actual scheduler and interaction: FIXED, 2 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-356](../tasks/FSPT-356.md) | Actual scheduler and interaction: FIXED, 2 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-357](../tasks/FSPT-357.md) | Actual scheduler and interaction: FIXED, 2 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-358](../tasks/FSPT-358.md) | Actual scheduler and interaction: FIXED, 2 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-359](../tasks/FSPT-359.md) | Actual scheduler and interaction: FIXED, 4 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-360](../tasks/FSPT-360.md) | Actual scheduler and interaction: FIXED, 4 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-361](../tasks/FSPT-361.md) | Actual scheduler and interaction: FIXED, 4 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-362](../tasks/FSPT-362.md) | Actual scheduler and interaction: FIXED, 4 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-363](../tasks/FSPT-363.md) | Actual scheduler and interaction: FIXED, 4 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-364](../tasks/FSPT-364.md) | Actual scheduler and interaction: ANIMATED_CACHE, 1 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-365](../tasks/FSPT-365.md) | Actual scheduler and interaction: ANIMATED_CACHE, 1 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-366](../tasks/FSPT-366.md) | Actual scheduler and interaction: ANIMATED_CACHE, 1 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-367](../tasks/FSPT-367.md) | Actual scheduler and interaction: ANIMATED_CACHE, 1 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-368](../tasks/FSPT-368.md) | Actual scheduler and interaction: ANIMATED_CACHE, 1 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-369](../tasks/FSPT-369.md) | Actual scheduler and interaction: ANIMATED_CACHE, 2 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-370](../tasks/FSPT-370.md) | Actual scheduler and interaction: ANIMATED_CACHE, 2 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-371](../tasks/FSPT-371.md) | Actual scheduler and interaction: ANIMATED_CACHE, 2 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-372](../tasks/FSPT-372.md) | Actual scheduler and interaction: ANIMATED_CACHE, 2 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-373](../tasks/FSPT-373.md) | Actual scheduler and interaction: ANIMATED_CACHE, 2 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-374](../tasks/FSPT-374.md) | Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-375](../tasks/FSPT-375.md) | Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-376](../tasks/FSPT-376.md) | Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-377](../tasks/FSPT-377.md) | Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-378](../tasks/FSPT-378.md) | Actual scheduler and interaction: ANIMATED_CACHE, 4 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-379](../tasks/FSPT-379.md) | Actual scheduler and interaction: LIVE, 1 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-380](../tasks/FSPT-380.md) | Actual scheduler and interaction: LIVE, 1 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-381](../tasks/FSPT-381.md) | Actual scheduler and interaction: LIVE, 1 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-382](../tasks/FSPT-382.md) | Actual scheduler and interaction: LIVE, 1 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-383](../tasks/FSPT-383.md) | Actual scheduler and interaction: LIVE, 1 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-384](../tasks/FSPT-384.md) | Actual scheduler and interaction: LIVE, 2 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-385](../tasks/FSPT-385.md) | Actual scheduler and interaction: LIVE, 2 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-386](../tasks/FSPT-386.md) | Actual scheduler and interaction: LIVE, 2 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-387](../tasks/FSPT-387.md) | Actual scheduler and interaction: LIVE, 2 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-388](../tasks/FSPT-388.md) | Actual scheduler and interaction: LIVE, 2 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-389](../tasks/FSPT-389.md) | Actual scheduler and interaction: LIVE, 4 spp, FIXED | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-390](../tasks/FSPT-390.md) | Actual scheduler and interaction: LIVE, 4 spp, ORBIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-391](../tasks/FSPT-391.md) | Actual scheduler and interaction: LIVE, 4 spp, DISCONTINUOUS_CUT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-392](../tasks/FSPT-392.md) | Actual scheduler and interaction: LIVE, 4 spp, MOVING_LIGHT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-393](../tasks/FSPT-393.md) | Actual scheduler and interaction: LIVE, 4 spp, MATERIAL_EDIT | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-316 |
| [FSPT-394](../tasks/FSPT-394.md) | Paused 64-spp quality/resource/timing for exact FIXED tier 250000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-303 |
| [FSPT-395](../tasks/FSPT-395.md) | Paused 64-spp quality/resource/timing for exact FIXED tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-304 |
| [FSPT-396](../tasks/FSPT-396.md) | Paused 64-spp quality/resource/timing for exact FIXED tier 4000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-305 |
| [FSPT-397](../tasks/FSPT-397.md) | Paused 64-spp quality/resource/timing for exact ANIMATED_CACHE tier 100000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-312 |
| [FSPT-398](../tasks/FSPT-398.md) | Paused 64-spp quality/resource/timing for exact ANIMATED_CACHE tier 500000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-313 |
| [FSPT-399](../tasks/FSPT-399.md) | Paused 64-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-314 |
| [FSPT-400](../tasks/FSPT-400.md) | Paused 64-spp quality/resource/timing for exact LIVE tier 100000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-306 |
| [FSPT-401](../tasks/FSPT-401.md) | Paused 64-spp quality/resource/timing for exact LIVE tier 500000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-307 |
| [FSPT-402](../tasks/FSPT-402.md) | Paused 64-spp quality/resource/timing for exact LIVE tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-308 |
| [FSPT-403](../tasks/FSPT-403.md) | Final 1024-spp quality/resource/timing for exact FIXED tier 250000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-303 |
| [FSPT-404](../tasks/FSPT-404.md) | Final 1024-spp quality/resource/timing for exact FIXED tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-304 |
| [FSPT-405](../tasks/FSPT-405.md) | Final 1024-spp quality/resource/timing for exact FIXED tier 4000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-305 |
| [FSPT-406](../tasks/FSPT-406.md) | Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 100000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-312 |
| [FSPT-407](../tasks/FSPT-407.md) | Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 500000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-313 |
| [FSPT-408](../tasks/FSPT-408.md) | Final 1024-spp quality/resource/timing for exact ANIMATED_CACHE tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-314 |
| [FSPT-409](../tasks/FSPT-409.md) | Final 1024-spp quality/resource/timing for exact LIVE tier 100000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-306 |
| [FSPT-410](../tasks/FSPT-410.md) | Final 1024-spp quality/resource/timing for exact LIVE tier 500000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-307 |
| [FSPT-411](../tasks/FSPT-411.md) | Final 1024-spp quality/resource/timing for exact LIVE tier 1000000 state | MB / FD | WIN_GUI_GPU | Yes | FSPT-317, FSPT-308 |
| [FSPT-412](../tasks/FSPT-412.md) | Review completed instance receipts: measure FIXED 250,000 triangles at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-413](../tasks/FSPT-413.md) | Review completed instance receipts: measure FIXED 1,000,000 triangles at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-414](../tasks/FSPT-414.md) | Review completed instance receipts: measure FIXED 4,000,000 triangles at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-415](../tasks/FSPT-415.md) | Review completed instance receipts: measure ANIMATED_CACHE 100,000 initial-particle origin at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-416](../tasks/FSPT-416.md) | Review completed instance receipts: measure ANIMATED_CACHE 500,000 initial-particle origin at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-417](../tasks/FSPT-417.md) | Review completed instance receipts: measure ANIMATED_CACHE 1,000,000 initial-particle origin at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-418](../tasks/FSPT-418.md) | Review completed instance receipts: measure LIVE authored 24-Hz Dam Break at all three Live profiles | FB / FD | REVIEW | Yes | 6; see card |
| [FSPT-419](../tasks/FSPT-419.md) | Review completed instance receipts: qualify the real adaptive scheduler and interaction cases | FB / FD | REVIEW | Yes | 49; see card |
| [FSPT-420](../tasks/FSPT-420.md) | Review completed instance receipts: measure every required Paused 64-spp profile row | FB / FD | REVIEW | Yes | 13; see card |
| [FSPT-421](../tasks/FSPT-421.md) | Review completed instance receipts: measure every required Final 1024-spp profile row | FB / FD | REVIEW | Yes | 13; see card |
| [FSPT-422](../tasks/FSPT-422.md) | Independently adjudicate simultaneous joint performance and quality | FD / FD | REVIEW | Yes | 20; see card |
