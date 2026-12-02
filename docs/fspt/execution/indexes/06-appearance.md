# Production materials, lighting, liquid optics and cameras

[Catalogue](../README.md) · [Current ledger](../ledger.json) · [Runbook](../RUN_TASK.md)

| Task | Outcome | Model / reviewer | Environment | Required baseline | Prerequisites |
| --- | --- | --- | --- | --- | --- |
| [FSPT-124](../tasks/FSPT-124.md) | Bind the appearance gap inventory to the exact source | OR / MB | HOST | Yes | FSPT-001 |
| [FSPT-125](../tasks/FSPT-125.md) | Inventory saved scene graphs in the certified Blender runtime | MB / FB | WIN_GPU | Yes | FSPT-124, FSPT-005 |
| [FSPT-126](../tasks/FSPT-126.md) | Freeze the finite compatibility rows and appearance interfaces | FD / FD | DOC | Yes | FSPT-125 |
| [FSPT-127](../tasks/FSPT-127.md) | Add owned immutable material and shading-input records | FB / FD | HOST | Yes | FSPT-126, FSPT-038 |
| [FSPT-128](../tasks/FSPT-128.md) | Verify camera shift, pixel aspect and animated transforms | MB / FB | HOST | Yes | FSPT-126 |
| [FSPT-129](../tasks/FSPT-129.md) | Extend existing optical evidence adapters for references, masks and uncertainty | FB / FD | HOST | Yes | FSPT-126 |
| [FSPT-130](../tasks/FSPT-130.md) | Freeze motion-blur sample ownership through existing playback/cache owners | FD / FD | DOC | Yes | FSPT-126, FSPT-123 |
| [FSPT-131](../tasks/FSPT-131.md) | Resolve active graph outputs and linked scalar/vector values | MB / FB | HOST | Yes | FSPT-127 |
| [FSPT-132](../tasks/FSPT-132.md) | Use evaluated shading normals separately from geometric boundary normals | FB / FD | HOST | Yes | FSPT-127, FSPT-038, FSPT-064 |
| [FSPT-133](../tasks/FSPT-133.md) | Freeze light records and intensity-unit conversion | FB / FD | HOST | Yes | FSPT-126, FSPT-127 |
| [FSPT-134](../tasks/FSPT-134.md) | Evaluate material node groups with explicit boundary sockets | MB / FB | HOST | Yes | FSPT-131 |
| [FSPT-135](../tasks/FSPT-135.md) | Evaluate required scalar math and Map Range operations | OF / FB | HOST | Yes | FSPT-131 |
| [FSPT-136](../tasks/FSPT-136.md) | Evaluate required color and MixRGB operations | OF / FB | HOST | Yes | FSPT-131 |
| [FSPT-137](../tasks/FSPT-137.md) | Evaluate UV and mapping coordinates from owned evaluated data | FB / FD | HOST | Yes | FSPT-127, FSPT-131, FSPT-038, FSPT-064 |
| [FSPT-138](../tasks/FSPT-138.md) | Implement the opaque dielectric Principled base and rough reflection | FD / FD | HOST | Yes | FSPT-127, FSPT-131, FSPT-064 |
| [FSPT-139](../tasks/FSPT-139.md) | Preserve truthful preview diagnostics and Final refusal for unresolved content | MB / FB | HOST | Yes | FSPT-126, FSPT-131 |
| [FSPT-140](../tasks/FSPT-140.md) | Implement point-light illumination and finite emitter size | FD / FD | HOST | Yes | FSPT-133 |
| [FSPT-141](../tasks/FSPT-141.md) | Implement sun-light direction, energy and angular extent | FD / FD | HOST | Yes | FSPT-133 |
| [FSPT-142](../tasks/FSPT-142.md) | Implement required area-light shapes and size normalization | FD / FD | HOST | Yes | FSPT-133 |
| [FSPT-143](../tasks/FSPT-143.md) | Sample owned image textures with declared interpolation and extension | FB / FD | HOST | Yes | FSPT-137 |
| [FSPT-144](../tasks/FSPT-144.md) | Resolve fluidsim_color and its authoritative fallback | MB / FB | HOST | Yes | FSPT-135, FSPT-136, FSPT-127 |
| [FSPT-145](../tasks/FSPT-145.md) | Resolve fluidsim_viscosity and mapped liquid roughness | MB / FB | HOST | Yes | FSPT-135, FSPT-127 |
| [FSPT-146](../tasks/FSPT-146.md) | Review complete coverage of inventoried procedural texture families | FD / FD | REVIEW | Yes | FSPT-126, FSPT-131, FSPT-137 |
| [FSPT-147](../tasks/FSPT-147.md) | Evaluate display_color for surface, particle and whitewater diagnostics | MB / FB | HOST | Yes | FSPT-127, FSPT-136 |
| [FSPT-148](../tasks/FSPT-148.md) | Implement required Principled metallic and specular controls | FD / FD | HOST | Yes | FSPT-138 |
| [FSPT-149](../tasks/FSPT-149.md) | Review complete coverage of additional required Principled families | FD / FD | REVIEW | Yes | FSPT-126, FSPT-138 |
| [FSPT-150](../tasks/FSPT-150.md) | Close required scene visibility, modifiers and instance appearance semantics | FB / FD | HOST | Yes | FSPT-126, FSPT-137, FSPT-132, FSPT-038, FSPT-064 |
| [FSPT-151](../tasks/FSPT-151.md) | Implement spot-light cone and blend semantics | FD / FD | HOST | Yes | FSPT-140 |
| [FSPT-152](../tasks/FSPT-152.md) | Apply image colorspaces exactly once during texture ingestion | FB / FD | HOST | Yes | FSPT-143 |
| [FSPT-153](../tasks/FSPT-153.md) | Translate Principled transmission weight and IOR into dielectric records | FB / FD | HOST | Yes | FSPT-138, FSPT-144, FSPT-145 |
| [FSPT-154](../tasks/FSPT-154.md) | Capture required visible particles as owned render primitives | FB / FD | HOST | Yes | 6; see card |
| [FSPT-155](../tasks/FSPT-155.md) | Implement required shader mixtures with correct weights and event semantics | FD / FD | HOST | Yes | FSPT-138, FSPT-148, FSPT-153, FSPT-136 |
| [FSPT-156](../tasks/FSPT-156.md) | Evaluate required normal maps and bump perturbations | FD / FD | HOST | Yes | FSPT-137, FSPT-152, FSPT-132 |
| [FSPT-157](../tasks/FSPT-157.md) | Render foam with its owned channel and authored material | MB / FB | HOST | Yes | FSPT-154, FSPT-138, FSPT-147 |
| [FSPT-158](../tasks/FSPT-158.md) | Render spray with its owned channel and authored material | MB / FB | HOST | Yes | FSPT-154, FSPT-138, FSPT-147 |
| [FSPT-159](../tasks/FSPT-159.md) | Render bubbles with their owned channel and selected material | FB / FD | HOST | Yes | FSPT-154, FSPT-153, FSPT-147 |
| [FSPT-160](../tasks/FSPT-160.md) | Translate required world graphs and rotated HDR environments | FB / FD | HOST | Yes | FSPT-134, FSPT-152, FSPT-133 |
| [FSPT-161](../tasks/FSPT-161.md) | Propagate animated graph parameters and image edits to radiance identity | FB / FD | HOST | Yes | 6; see card |
| [FSPT-162](../tasks/FSPT-162.md) | Integrate whitewater aggregate and species visibility with liquid output | FB / FD | HOST | Yes | FSPT-157, FSPT-158, FSPT-159 |
| [FSPT-163](../tasks/FSPT-163.md) | Sample emissive geometry without changing its authored emission | FD / FD | HOST | Yes | FSPT-152, FSPT-155, FSPT-133, FSPT-064 |
| [FSPT-164](../tasks/FSPT-164.md) | Align scattering-event caps and Russian roulette with the frozen path contract | FD / FD | HOST | Yes | FSPT-155 |
| [FSPT-165](../tasks/FSPT-165.md) | Integrate next-event estimation, MIS and environment importance sampling | FD / FD | HOST | Yes | 7; see card |
| [FSPT-166](../tasks/FSPT-166.md) | Track nested dielectric media and overlapping boundaries | FD / FD | HOST | Yes | FSPT-153, FSPT-132, FSPT-164 |
| [FSPT-167](../tasks/FSPT-167.md) | Implement Final thin-lens depth of field | FD / FD | HOST | Yes | FSPT-128, FSPT-164 |
| [FSPT-168](../tasks/FSPT-168.md) | Integrate owned shutter sampling for camera and fixed-topology motion | FD / FD | HOST | Yes | FSPT-130, FSPT-128, FSPT-164 |
| [FSPT-169](../tasks/FSPT-169.md) | Apply depth-dependent absorption in meter-based media | FD / FD | HOST | Yes | FSPT-166 |
| [FSPT-170](../tasks/FSPT-170.md) | Implement rough dielectric transmission and its smooth limit | FD / FD | HOST | Yes | FSPT-153, FSPT-155, FSPT-166, FSPT-165 |
| [FSPT-171](../tasks/FSPT-171.md) | Qualify whitewater and emissive lighting together | FD / FD | WIN_GPU | Yes | FSPT-162, FSPT-163, FSPT-165, FSPT-129, FSPT-005 |
| [FSPT-172](../tasks/FSPT-172.md) | Qualify the frozen Final depth-of-field fixture | FD / FD | WIN_GPU | Yes | FSPT-167, FSPT-129, FSPT-005 |
| [FSPT-173](../tasks/FSPT-173.md) | Integrate topology-changing fluid shutter samples without index correspondence | FD / FD | HOST | Yes | FSPT-130, FSPT-168, FSPT-123 |
| [FSPT-174](../tasks/FSPT-174.md) | Implement the requested liquid volumetric scattering | FD / FD | HOST | Yes | FSPT-166, FSPT-169, FSPT-165 |
| [FSPT-175](../tasks/FSPT-175.md) | Preserve thin interfaces under translated coordinates and ray offsets | FD / FD | HOST | Yes | FSPT-132, FSPT-156, FSPT-166, FSPT-170 |
| [FSPT-176](../tasks/FSPT-176.md) | Qualify water-in-glass, air bubbles and overlapping media | FD / FD | WIN_GPU | Yes | 6; see card |
| [FSPT-177](../tasks/FSPT-177.md) | Prove Fresnel reflection probabilities at frozen confidence | FD / FD | WIN_GPU | Yes | FSPT-166, FSPT-170, FSPT-129, FSPT-005 |
| [FSPT-178](../tasks/FSPT-178.md) | Prove Snell directions and total-internal-reflection leakage | FD / FD | WIN_GPU | Yes | FSPT-166, FSPT-170, FSPT-129, FSPT-005 |
| [FSPT-179](../tasks/FSPT-179.md) | Qualify rigid and topology-changing Final motion blur | FD / FD | WIN_GPU | Yes | FSPT-168, FSPT-173, FSPT-129, FSPT-005 |
| [FSPT-180](../tasks/FSPT-180.md) | Qualify clear/tinted slabs and the water-sphere fixture | FD / FD | WIN_GPU | Yes | 6; see card |
| [FSPT-181](../tasks/FSPT-181.md) | Qualify rough and opaque scattering liquids | FD / FD | WIN_GPU | Yes | 7; see card |
| [FSPT-182](../tasks/FSPT-182.md) | Qualify baseline small-light caustic energy and structure | FD / FD | WIN_GPU | Yes | 7; see card |
| [FSPT-183](../tasks/FSPT-183.md) | Qualify frozen splash, sheets, filaments and surface-wave detail | FD / FD | WIN_GPU | Yes | FSPT-132, FSPT-156, FSPT-175, FSPT-129, FSPT-005 |
| [FSPT-184](../tasks/FSPT-184.md) | Qualify animated breakup, disocclusion and camera/edit transitions | FD / FD | WIN_GUI_GPU | Yes | 7; see card |
| [FSPT-185](../tasks/FSPT-185.md) | Prove slab transmission energy with absorption and units | FD / FD | WIN_GPU | Yes | FSPT-169, FSPT-180, FSPT-129, FSPT-005 |
| [FSPT-186](../tasks/FSPT-186.md) | Qualify Live one-sample native-1080p appearance | FD / FD | WIN_GUI_GPU | Yes | 13; see card |
| [FSPT-187](../tasks/FSPT-187.md) | Qualify Live two-sample native-1080p appearance | FD / FD | WIN_GUI_GPU | Yes | 13; see card |
| [FSPT-188](../tasks/FSPT-188.md) | Qualify Live four-sample native-1080p appearance | FD / FD | WIN_GUI_GPU | Yes | 13; see card |
| [FSPT-189](../tasks/FSPT-189.md) | Qualify Paused 64-sample native-1080p appearance | FD / FD | WIN_GPU | Yes | 12; see card |
| [FSPT-190](../tasks/FSPT-190.md) | Qualify Final 1024-sample native-1080p appearance | FD / FD | WIN_GPU | Yes | 12; see card |
| [FSPT-191](../tasks/FSPT-191.md) | Review optical imagery independently against the frozen rubric | VR / FD | REVIEW | Yes | FSPT-186, FSPT-187, FSPT-188, FSPT-189, FSPT-190 |
| [FSPT-192](../tasks/FSPT-192.md) | Close source appearance integration on one immutable candidate | FB / FD | REVIEW | Yes | 11; see card |
