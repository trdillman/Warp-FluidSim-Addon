# Conditional authenticated gateway and native transport work

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-214](../tasks/FSPT-214.md) | Refresh gateway source, canonical schema and retained v1 evidence | MB / FD | DOC | Conditional | FSPT-001 |
| [FSPT-215](../tasks/FSPT-215.md) | Review completed instance receipts: repeat every claimed gateway/native route in the exact installed package | FB / FD | REVIEW | Conditional | FSPT-431 |
| [FSPT-216](../tasks/FSPT-216.md) | Review completed instance receipts: integrate the selected native mesh transport into the FSPT source route | FB / FD | REVIEW | Conditional | FSPT-123, FSPT-192 |
| [FSPT-217](../tasks/FSPT-217.md) | Review completed instance receipts: integrate selected RGBA shared-image presentation into FSPT | FB / FD | REVIEW | Conditional | FSPT-123, FSPT-192 |
| [FSPT-218](../tasks/FSPT-218.md) | Freeze closed acquire/attach shapes and canonical descriptor digest | FD / FD | DOC | Conditional | FSPT-214 |
| [FSPT-219](../tasks/FSPT-219.md) | Review completed instance receipts: seal mode-specific gateway-to-FSPT qualification evidence | FB / FD | REVIEW | Conditional | FSPT-215 |
| [FSPT-220](../tasks/FSPT-220.md) | Freeze authenticated owner and delegate authority boundaries | FD / FD | DOC | Conditional | FSPT-214, FSPT-218 |
| [FSPT-221](../tasks/FSPT-221.md) | Freeze v2 receipt semantics and sufficient per-stage budgets | FD / FD | DOC | Conditional | FSPT-218, FSPT-220 |
| [FSPT-222](../tasks/FSPT-222.md) | Implement one durable exclusive acquisition and launch reconciliation | FB / FD | HOST | Conditional | FSPT-218, FSPT-220, FSPT-221 |
| [FSPT-223](../tasks/FSPT-223.md) | Implement redacted single-use scoped grant minting | FB / FD | HOST | Conditional | FSPT-218, FSPT-220, FSPT-221 |
| [FSPT-224](../tasks/FSPT-224.md) | Nominate one SDK/mesh candidate and native prerequisite manifest | MB / FD | DOC | Conditional | FSPT-214, FSPT-221, FSPT-005 |
| [FSPT-225](../tasks/FSPT-225.md) | Implement atomic attachment claim with zero acquisitions | FD / FD | HOST | Conditional | FSPT-222, FSPT-223 |
| [FSPT-226](../tasks/FSPT-226.md) | Bind suspended typed launches to bounded Windows jobs | FD / FD | HOST | Conditional | FSPT-222, FSPT-218, FSPT-221 |
| [FSPT-227](../tasks/FSPT-227.md) | Bind exact GEO-01 eleven-trial inventory and helper hashes | OR / FD | DOC | Conditional | FSPT-224 |
| [FSPT-228](../tasks/FSPT-228.md) | Freeze the actual supported RGBA shared-image interoperability route | FD / FD | DOC | Conditional | FSPT-224 |
| [FSPT-229](../tasks/FSPT-229.md) | Bind readiness to exact listener, profile and bootstrap identity | FB / FD | HOST | Conditional | FSPT-226, FSPT-221 |
| [FSPT-230](../tasks/FSPT-230.md) | Review completed instance receipts: replay GEO evidence after process, listener and lease retirement | FB / FD | REVIEW | Conditional | FSPT-227 |
| [FSPT-231](../tasks/FSPT-231.md) | Review completed instance receipts: implement and qualify the bounded RGBA image transport probe | FB / FD | REVIEW | Conditional | FSPT-228, FSPT-224 |
| [FSPT-232](../tasks/FSPT-232.md) | Review completed instance receipts: review same-candidate native capabilities and route-adoption proposal | FB / FD | REVIEW | Conditional | FSPT-224, FSPT-227 |
| [FSPT-233](../tasks/FSPT-233.md) | Enforce live epoch, TTL and deadline before resume and dispatch | FD / FD | HOST | Conditional | FSPT-221, FSPT-226, FSPT-229 |
| [FSPT-234](../tasks/FSPT-234.md) | Implement principal-scoped status, execution and cancellation reconciliation | FB / FD | HOST | Conditional | FSPT-222, FSPT-220, FSPT-233 |
| [FSPT-235](../tasks/FSPT-235.md) | Implement truthful drain, settlement and no-early-regrant fencing | FD / FD | HOST | Conditional | FSPT-226, FSPT-229, FSPT-233, FSPT-234 |
| [FSPT-236](../tasks/FSPT-236.md) | Implement durable restart and protected reaper recovery | FD / FD | HOST | Conditional | FSPT-235, FSPT-222 |
| [FSPT-237](../tasks/FSPT-237.md) | Bind sampled isolation and v2 receipts to the owned process tree | FB / FD | HOST | Conditional | FSPT-221, FSPT-229, FSPT-235 |
| [FSPT-238](../tasks/FSPT-238.md) | Actual acquire_exclusive instance of Run actual gateway schema and mode integration controls | MB / FD | HOST | Conditional | FSPT-222, FSPT-218, FSPT-237 |
| [FSPT-239](../tasks/FSPT-239.md) | Actual attach_existing instance of Run actual gateway schema and mode integration controls | MB / FD | HOST | Conditional | FSPT-222, FSPT-218, FSPT-237, FSPT-225 |
| [FSPT-240](../tasks/FSPT-240.md) | Review completed instance receipts: run actual gateway schema and mode integration controls | FB / FD | REVIEW | Conditional | FSPT-222, FSPT-218, FSPT-237 |
| [FSPT-241](../tasks/FSPT-241.md) | Run attachment authority, grant-expiry and secret controls | FD / FD | HOST | Conditional | FSPT-225, FSPT-234, FSPT-237 |
| [FSPT-242](../tasks/FSPT-242.md) | Actual acquire_exclusive instance of Run durable duplicate, changed-retry and response-loss integration | FD / FD | HOST | Conditional | FSPT-222, FSPT-234, FSPT-236, FSPT-237 |
| [FSPT-243](../tasks/FSPT-243.md) | Review completed instance receipts: run durable duplicate, changed-retry and response-loss integration | FB / FD | REVIEW | Conditional | FSPT-222, FSPT-234, FSPT-236, FSPT-237 |
| [FSPT-244](../tasks/FSPT-244.md) | Actual attach_existing instance of Run durable duplicate, changed-retry and response-loss integration | FD / FD | HOST | Conditional | 6; see card |
| [FSPT-245](../tasks/FSPT-245.md) | Actual acquire_exclusive instance of Prove real inert Windows job containment and listener binding | FD / FD | WIN_HOST | Conditional | FSPT-226, FSPT-229, FSPT-238, FSPT-242 |
| [FSPT-246](../tasks/FSPT-246.md) | Review completed instance receipts: prove real inert Windows job containment and listener binding | FB / FD | REVIEW | Conditional | FSPT-226, FSPT-229, FSPT-240, FSPT-243 |
| [FSPT-247](../tasks/FSPT-247.md) | Actual attach_existing instance of Prove real inert Windows job containment and listener binding | FD / FD | WIN_HOST | Conditional | 6; see card |
| [FSPT-248](../tasks/FSPT-248.md) | Actual acquire_exclusive instance of Prove post-claim epoch and TTL enforcement on an inert Windows job | FD / FD | WIN_HOST | Conditional | FSPT-233, FSPT-245 |
| [FSPT-249](../tasks/FSPT-249.md) | Review completed instance receipts: prove post-claim epoch and TTL enforcement on an inert Windows job | FB / FD | REVIEW | Conditional | FSPT-233, FSPT-246 |
| [FSPT-250](../tasks/FSPT-250.md) | Actual attach_existing instance of Prove post-claim epoch and TTL enforcement on an inert Windows job | FD / FD | WIN_HOST | Conditional | FSPT-233, FSPT-247, FSPT-225, FSPT-241 |
| [FSPT-251](../tasks/FSPT-251.md) | Actual acquire_exclusive instance of Prove owner-release drain and no early regrant on Windows | FD / FD | WIN_HOST | Conditional | FSPT-235, FSPT-245, FSPT-248 |
| [FSPT-252](../tasks/FSPT-252.md) | Review completed instance receipts: prove owner-release drain and no early regrant on Windows | FB / FD | REVIEW | Conditional | FSPT-235, FSPT-246, FSPT-249 |
| [FSPT-253](../tasks/FSPT-253.md) | Actual attach_existing instance of Prove owner-release drain and no early regrant on Windows | FD / FD | WIN_HOST | Conditional | FSPT-235, FSPT-247, FSPT-250, FSPT-225, FSPT-241 |
| [FSPT-254](../tasks/FSPT-254.md) | Actual acquire_exclusive instance of Prove restart, reaper and orphan recovery on Windows | FD / FD | WIN_HOST | Conditional | FSPT-236, FSPT-245, FSPT-251 |
| [FSPT-255](../tasks/FSPT-255.md) | Review completed instance receipts: prove restart, reaper and orphan recovery on Windows | FB / FD | REVIEW | Conditional | FSPT-236, FSPT-246, FSPT-252 |
| [FSPT-256](../tasks/FSPT-256.md) | Actual attach_existing instance of Prove restart, reaper and orphan recovery on Windows | FD / FD | WIN_HOST | Conditional | FSPT-236, FSPT-247, FSPT-253, FSPT-225, FSPT-241 |
| [FSPT-257](../tasks/FSPT-257.md) | Independently accept the v2 acquisition integration boundary | FD / FD | REVIEW | Conditional | 6; see card |
| [FSPT-258](../tasks/FSPT-258.md) | Independently accept the v2 attachment integration boundary | FD / FD | REVIEW | Conditional | 8; see card |
| [FSPT-259](../tasks/FSPT-259.md) | Run HOST-01 native 3→0→3 via acquire_exclusive | FB / FD | WIN_GUI_GPU | Conditional | FSPT-257, FSPT-224 |
| [FSPT-260](../tasks/FSPT-260.md) | Bind exact-source FSPT functional routes to acquire_exclusive | FB / FD | WIN_GUI_GPU | Conditional | 8; see card |
| [FSPT-261](../tasks/FSPT-261.md) | Run HOST-01 native 3→0→3 via attach_existing | FB / FD | WIN_GUI_GPU | Conditional | FSPT-258, FSPT-224 |
| [FSPT-262](../tasks/FSPT-262.md) | Run all GEO-01 trials via acquire_exclusive on the HOST candidate | FB / FD | WIN_GUI_GPU | Conditional | FSPT-259, FSPT-227 |
| [FSPT-263](../tasks/FSPT-263.md) | Actual RGBA native probe through qualified acquire_exclusive | FD / FD | WIN_GUI_GPU | Conditional | FSPT-228, FSPT-259 |
| [FSPT-264](../tasks/FSPT-264.md) | Bind exact-source FSPT functional routes to attach_existing | FB / FD | WIN_GUI_GPU | Conditional | 8; see card |
| [FSPT-265](../tasks/FSPT-265.md) | Exact installed package via acquire_exclusive; selected transport claims require their native bindings | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-260, FSPT-020 |
| [FSPT-266](../tasks/FSPT-266.md) | Run all GEO-01 trials via attach_existing on the HOST candidate | FB / FD | WIN_GUI_GPU | Conditional | FSPT-261, FSPT-227 |
| [FSPT-267](../tasks/FSPT-267.md) | Post-retirement replay for acquire_exclusive | MB / FD | HOST | Conditional | FSPT-227, FSPT-262 |
| [FSPT-268](../tasks/FSPT-268.md) | Actual RGBA native probe through qualified attach_existing | FD / FD | WIN_GUI_GPU | Conditional | FSPT-228, FSPT-261 |
| [FSPT-269](../tasks/FSPT-269.md) | Independent actual RGBA capability/adoption review through acquire_exclusive; mesh qualification does not substitute | FD / FD | REVIEW | Conditional | FSPT-224, FSPT-263 |
| [FSPT-270](../tasks/FSPT-270.md) | Exact installed package via attach_existing; selected transport claims require their native bindings | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-264, FSPT-020 |
| [FSPT-271](../tasks/FSPT-271.md) | Seal only the declared acquire_exclusive FSPT capability matrix | FD / FD | REVIEW | Conditional | FSPT-265 |
| [FSPT-272](../tasks/FSPT-272.md) | Post-retirement replay for attach_existing | MB / FD | HOST | Conditional | FSPT-227, FSPT-266 |
| [FSPT-273](../tasks/FSPT-273.md) | Same-candidate SDK/mesh capability review for acquire_exclusive; selected RGBA subrow is required separately | FD / FD | REVIEW | Conditional | FSPT-224, FSPT-259, FSPT-262, FSPT-267 |
| [FSPT-274](../tasks/FSPT-274.md) | Independent actual RGBA capability/adoption review through attach_existing; mesh qualification does not substitute | FD / FD | REVIEW | Conditional | FSPT-224, FSPT-268 |
| [FSPT-275](../tasks/FSPT-275.md) | Seal only the declared attach_existing FSPT capability matrix | FD / FD | REVIEW | Conditional | FSPT-270 |
| [FSPT-276](../tasks/FSPT-276.md) | Actual FSPT source RGBA presentation integration via acquire_exclusive | FD / FD | WIN_GUI_GPU | Conditional | FSPT-269, FSPT-263, FSPT-123, FSPT-192 |
| [FSPT-277](../tasks/FSPT-277.md) | Same-candidate SDK/mesh capability review for attach_existing; selected RGBA subrow is required separately | FD / FD | REVIEW | Conditional | FSPT-224, FSPT-261, FSPT-266, FSPT-272 |
| [FSPT-278](../tasks/FSPT-278.md) | Exact installed FSPT claim via acquire_exclusive and rgba_shared_image; requires actual product-route integration and parity before this repetition | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-265, FSPT-276 |
| [FSPT-279](../tasks/FSPT-279.md) | Actual FSPT source native mesh integration/parity via acquire_exclusive | FD / FD | WIN_GUI_GPU | Conditional | FSPT-273, FSPT-123, FSPT-192 |
| [FSPT-280](../tasks/FSPT-280.md) | Actual FSPT source RGBA presentation integration via attach_existing | FD / FD | WIN_GUI_GPU | Conditional | FSPT-274, FSPT-268, FSPT-123, FSPT-192 |
| [FSPT-281](../tasks/FSPT-281.md) | Exact installed FSPT claim via acquire_exclusive and vulkan_mesh; requires actual product-route integration and parity before this repetition | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-265, FSPT-279 |
| [FSPT-282](../tasks/FSPT-282.md) | Exact installed FSPT claim via attach_existing and rgba_shared_image; requires actual product-route integration and parity before this repetition | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-270, FSPT-280 |
| [FSPT-283](../tasks/FSPT-283.md) | Seal selected actual installed FSPT acquire_exclusive/rgba_shared_image evidence | FD / FD | REVIEW | Conditional | FSPT-278 |
| [FSPT-284](../tasks/FSPT-284.md) | Actual FSPT source native mesh integration/parity via attach_existing | FD / FD | WIN_GUI_GPU | Conditional | FSPT-277, FSPT-123, FSPT-192 |
| [FSPT-285](../tasks/FSPT-285.md) | Exact installed FSPT claim via attach_existing and vulkan_mesh; requires actual product-route integration and parity before this repetition | FB / FD | WIN_GUI_GPU | Conditional | FSPT-429, FSPT-270, FSPT-284 |
| [FSPT-286](../tasks/FSPT-286.md) | Seal selected actual installed FSPT acquire_exclusive/vulkan_mesh evidence | FD / FD | REVIEW | Conditional | FSPT-281 |
| [FSPT-287](../tasks/FSPT-287.md) | Seal selected actual installed FSPT attach_existing/rgba_shared_image evidence | FD / FD | REVIEW | Conditional | FSPT-282 |
| [FSPT-288](../tasks/FSPT-288.md) | Seal selected actual installed FSPT attach_existing/vulkan_mesh evidence | FD / FD | REVIEW | Conditional | FSPT-285 |
