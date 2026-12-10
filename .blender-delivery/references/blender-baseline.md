# Derive Blender product obligations

Use these categories as discovery prompts. For each category record an applicable
disposition or a product-specific reason for N/A. Derive domain obligations from
the owner's vision and public claims before inspecting the current tests.

| Category | Questions to apply to this product |
| --- | --- |
| installation | Can the intended user install, enable, upgrade and recover missing dependencies on supported Blender/platform versions? |
| authoring | Can the artist create, edit and recreate advertised results through public controls and declared assets? |
| host-integration | Do editor, mode, context, undo/redo, duplicate, delete, scene changes and registration behave correctly? |
| usability | Can the user find controls, understand disabled states and errors, and recover from ordinary mistakes? |
| long-operations | Are expensive operations responsive, cancellable and safely cleaned up where relevant? |
| data-integrity | What authored data and outputs survive save/reopen, failure, reset and changes over time? |
| correctness-performance | Which invariants, reference cases, resource limits and responsiveness measures support the product promise? |
| delivery | Does installation, documentation, output/render/export and the tested artifact match what the user receives? |

Add obligations for the actual product. For a camera tool, consider animation
timing, active camera ownership and non-destructive edits. For a material tool,
consider shader targets, assignment ownership and rendering consistency. For a
rig tool, consider coordinate spaces, pose persistence and action ownership.
These examples suggest questions and do not make features mandatory by default.

Write public journeys with starting state, exact controls, assertions, environment
and evidence requirements. Identify which user data each action owns. Include
first-use Blender modals, empty selection, unsuitable input and adverse states
according to risk. A requirement left out of the contract cannot be recovered by
a format validator. Independent vision-first discovery remains agent work.
