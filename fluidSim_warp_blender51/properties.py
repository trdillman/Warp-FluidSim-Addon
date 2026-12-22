"""Blender property groups for the FluidSim Warp add-on.

Domain-level settings (on the domain object) drive the solver; scene-level
settings hold interface, playback, cache and output state; object-level
settings tag scene objects as sources / colliders / sinks. Property definitions import only
pure enum and snippet metadata so registration never touches Warp/CUDA.
"""

from __future__ import annotations


import bpy
from bpy.props import (
    BoolProperty,
    BoolVectorProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)

# The source UI schema the tagging operators stamp (``blender/sources.py``);
# see ``CURRENT_SOURCE_UI_SCHEMA`` for what each version means.
from .blender.scene_inputs import CURRENT_SOURCE_UI_SCHEMA as _CURRENT_SOURCE_UI_SCHEMA
from .sim import constants as _C
from .sim.enums import (
    BlendMode,
    LimitBehavior,
    MeshEvaluationMode,
    MeshSinkRegionMode,
    ParticleSampleType,
    ProjectNonDivergentSolver,
    RelaxMode,
    SdfFilterType,
    SurfaceResolutionMode,
    SurfaceUpdateCadence,
    SourceGeometryMode,
    SourceShapeForceType,
    SourceShapeShape,
    SourceShapeSourceMode,
    SourceEmissionMode,
    SourceShapeType,
    TraceMode,
    ViscositySolver,
    enum_items,
)


def _items(enum_cls, descriptions=None):
    return enum_items(enum_cls, descriptions)


LIQUID_VIEW_ITEMS = (
    ("HIDDEN", "None", "Exclude liquid surface and particles from rendering"),
    ("SURFACE", "Surface", "Include the liquid surface in rendering"),
    ("PARTICLES", "Particles", "Include liquid particles in rendering"),
    ("SURFACE_PARTICLES", "Surface + Particles", "Include both surface and particles in rendering"),
)


LIQUID_ATTR_ITEMS = (
    ("NONE", "Material", "Use the assigned material color"),
    ("COLOR", "Source Color", "Display the persistent source colors and their mixed result"),
    ("HEIGHT", "Height", "Color by world-space height"),
    ("SPEED", "Speed", "Color by liquid velocity magnitude"),
    ("TEMPERATURE", "Temperature", "Color by particle temperature attribute"),
    ("VISCOSITY", "Viscosity", "Color by particle viscosity attribute"),
    ("DENSITY", "Density", "Color by particle density attribute"),
)


PARTICLE_ATTR_ITEMS = LIQUID_ATTR_ITEMS + (
    ("AGE", "Age", "Color by particle age"),
    ("LIFE", "Life", "Color by particle life span"),
)


WHITEWATER_ATTR_ITEMS = (
    ("NONE", "Material", "Use the assigned material color"),
    ("HEIGHT", "Height", "Color by world-space height"),
    ("SPEED", "Speed", "Color by whitewater velocity magnitude"),
    ("AGE", "Age", "Color by whitewater age"),
    ("LIFE", "Life", "Color by whitewater life span"),
    ("TYPE", "Type", "Color by persistent foam, bubble, and spray type"),
)


WHITEWATER_OUTPUT_ITEMS = (
    ("COMBINED", "Combined", "Publish one fast whitewater point pool with a type attribute"),
    ("SEPARATE", "Separate", "Publish independently materialized foam, bubble, and spray outputs"),
    ("BOTH", "Combined + Separate", "Publish the combined preview pool and all three typed outputs"),
)


# Saved files store the item number (0, 1), not SdfFilterType's value; the
# solver converts by identifier, so these numbers must never change.
SURFACE_SMOOTH_ITEMS = (
    ("BOX", "Box", "Average nearby SDF samples for broad, inexpensive smoothing that can soften volume", 0),
    ("MEAN_CURVATURE_FLOW", "Mean Curvature", "Move the SDF along estimated curvature for rounder features with better shape preservation", 1),
)

# SourceHeightBackMode without INFINITE, which the solver cannot run. The
# numbers are SourceHeightBackMode values and are stored in saved files; a
# 1.x file that saved INFINITE (0) reads back as "" and is rejected with a
# message by the height-source gather.
HEIGHT_BACK_MODE_ITEMS = (
    ("FLAT", "Flat", "Close the height region with a flat back surface at Base Height", 1),
    ("PROFILE", "Profile", "Shape the back surface from the selected grayscale Height Profile", 2),
)


# Two-tier UI disclosure (design D2). These are presentation-only settings:
# they change which panels and controls the add-on shows, never solver state.
UI_MODE_ITEMS = (
    ("BASIC", "Basic", "Show the everyday controls"),
    ("ADVANCED", "Advanced", "Show every control, for fine tuning"),
)
QUALITY_ITEMS = (
    # The numbers are what saved files store; keep them when adding tiers.
    ("DRAFT", "Draft", "Fast blocking. Coarse, quick to play", 0),
    ("PREVIEW", "Preview", "Live playback with good motion", 1),
    ("FINAL", "Final", "Render quality. Slower to simulate", 2),
    ("ULTRA", "Ultra", "Hero shots. Bake it, too slow to play live", 4),
    ("CUSTOM", "Custom", "Keep your own resolution and solver settings", 3),
)
# Basic-tier headline for the 33 per-attribute export toggles (design D2, spec §8).
# Presentation-only for now: the per-attribute inventory in Advanced remains the
# source of truth; wiring this preset to those toggles is deferred to the Chunk 3+
# data-model work (it affects cache identity, so it must land with the migration).
_LIQUID_VIEW_SYNCING = False


def _follow_render_flags(self, was_surface, was_particles):
    """Move an output's viewport eye with its render flag when that flag changes.

    The eye and the render icon start linked, as they were before the eyes
    existed. Clicking an eye afterwards splits them for that output only.
    """
    if self.show_surface != was_surface and not getattr(self, "view_surface_overridden", False):
        self.view_surface = self.show_surface
    if self.show_particles != was_particles and not getattr(self, "view_particles_overridden", False):
        self.view_particles = self.show_particles


def _apply_liquid_view_mode(self, context):
    global _LIQUID_VIEW_SYNCING
    if _LIQUID_VIEW_SYNCING:
        return
    _LIQUID_VIEW_SYNCING = True
    try:
        was = (bool(self.show_surface), bool(self.show_particles))
        mode = self.liquid_view_mode
        self.show_surface = mode in {"SURFACE", "SURFACE_PARTICLES"}
        self.show_particles = mode in {"PARTICLES", "SURFACE_PARTICLES"}
        _follow_render_flags(self, *was)
    finally:
        _LIQUID_VIEW_SYNCING = False
    _request_output_refresh(self, context)


def _sync_liquid_view_mode(self, context):
    global _LIQUID_VIEW_SYNCING
    if _LIQUID_VIEW_SYNCING:
        return
    _LIQUID_VIEW_SYNCING = True
    try:
        # The menu still holds the value from before this edit, so it says
        # which flag just changed.
        previous = self.liquid_view_mode
        was = (previous in {"SURFACE", "SURFACE_PARTICLES"},
               previous in {"PARTICLES", "SURFACE_PARTICLES"})
        if self.show_surface and self.show_particles:
            self.liquid_view_mode = "SURFACE_PARTICLES"
        elif self.show_surface:
            self.liquid_view_mode = "SURFACE"
        elif self.show_particles:
            self.liquid_view_mode = "PARTICLES"
        else:
            self.liquid_view_mode = "HIDDEN"
        _follow_render_flags(self, *was)
    finally:
        _LIQUID_VIEW_SYNCING = False
    _request_output_refresh(self, context)


def _request_scene_update(context, action):
    scene = getattr(context, "scene", None) if context is not None else None
    if scene is None:
        return
    try:
        from .blender import pending_settings

        pending_settings.request_scene_update(scene, action)
    except Exception as exc:  # noqa: BLE001 - property callbacks must be safe
        try:
            scene.fluidsim.status = f"Settings changed; auto-update failed: {exc}"
        except Exception:  # noqa: BLE001
            pass


def _request_rebuild(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.REBUILD)


def _quality_changed(self, context):
    """Write the chosen Quality tier into the domain, then ask for a rebuild."""
    from .blender.quality_tiers import on_quality_changed

    scene = getattr(self, "id_data", None) or getattr(context, "scene", None)
    if scene is not None:
        on_quality_changed(scene)
    _request_rebuild(self, context)


def _domain_object_changed(self, context):
    """A newly assigned domain gets the Quality tier the artist already chose."""
    from .blender.quality_tiers import on_domain_assigned

    scene = getattr(self, "id_data", None) or getattr(context, "scene", None)
    if scene is not None:
        on_domain_assigned(scene)
    _request_rebuild(self, context)


def _request_reset(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.RESET)


def _request_live(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.LIVE)


def _request_sync(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.SYNC)


def _deck_shown_changed(self, context):
    """Presentation only: redraw the 3D Views that draw (or stop drawing) the Deck."""
    try:
        from .blender.deck import sync_runtime

        sync_runtime(context)
    except Exception as exc:  # noqa: BLE001 - a property update must never raise
        print(f"FluidSim Liquid Deck: could not refresh the viewport: {exc!r}")




def _update_object_role(self, context):
    """A role chosen in the Role dropdown gets the schema the panel draws.

    Below the current schema the runtime ignores the region and sampling
    controls the Object panel shows for sources, sinks and field sources, so
    a dropdown-tagged object is brought to the schema the "Set Selected as"
    operators stamp; a new liquid source inherits Liquid Sampling as theirs do.
    An object already at the sampling schema (4) keeps its sampling choice.
    """
    if (self.role in {"SOURCE", "SINK", "FIELD"}
            and int(self.source_ui_schema_version) < _CURRENT_SOURCE_UI_SCHEMA):
        schema = int(self.source_ui_schema_version)
        if self.role == "SOURCE" and schema < 4:
            self.source_sampling_mode = "INHERIT"
            self.source_sampling_multiplier = 1.0
        self.source_ui_schema_version = _CURRENT_SOURCE_UI_SCHEMA
        if schema < 3:
            # A Mesh geometry chosen before the role must survive the stamp.
            _forward_legacy_geometry(self)
    _request_reset(self, context)


_MESH_REGION_KINDS = frozenset({"MESH_SOLID", "MESH_SHELL"})


def _legacy_sink_mesh_kind(pg) -> str:
    return ("MESH_SOLID" if getattr(pg, "sink_region_mode", "SOLID") == "SOLID"
            else "MESH_SHELL")


def _forward_legacy_geometry(pg) -> None:
    """Carry a legacy ``geometry_mode = 'MESH'`` into the region kinds.

    From source UI schema 3 the runtime reads only the Emission/Removal Region
    kinds, so a script that writes the older ``geometry_mode`` (and
    ``sink_region_mode``) would otherwise get an analytic box silently. An
    analytic region kind is switched to the mesh kind the legacy fields mean
    (see ``scene_inputs.legacy_region_kinds``); a region kind already chosen
    is never overridden, and Analytic writes change nothing.
    """
    if getattr(pg, "geometry_mode", "ANALYTIC") != "MESH":
        return
    if getattr(pg, "source_region_kind", "ANALYTIC") == "ANALYTIC":
        pg.source_region_kind = "MESH_SHELL"
    if getattr(pg, "sink_region_kind", "ANALYTIC") == "ANALYTIC":
        pg.sink_region_kind = _legacy_sink_mesh_kind(pg)


def _update_geometry_mode(self, context):
    """Legacy Region alias: a Mesh write reaches the schema-3 region kinds."""
    if int(getattr(self, "source_ui_schema_version", 0) or 0) >= 3:
        _forward_legacy_geometry(self)
    _request_sync(self, context)


def _update_sink_region_mode(self, context):
    """Legacy Sink Region alias: solid/surface picks the mesh removal kind."""
    if (int(getattr(self, "source_ui_schema_version", 0) or 0) >= 3
            and getattr(self, "sink_region_kind", "ANALYTIC") in _MESH_REGION_KINDS):
        desired = _legacy_sink_mesh_kind(self)
        if self.sink_region_kind != desired:
            self.sink_region_kind = desired
    _request_sync(self, context)


def _update_field_region_kind(self, context):
    """Keep field payload controls reachable for the selected coverage mode."""
    if self.field_region_kind != "VOLUME_GRID" and self.field_value_source != "CONSTANT":
        self.field_value_source = "CONSTANT"
    _request_sync(self, context)


def _update_field_value_source(self, context):
    """Volume payloads require volume-grid coverage and its mapping panel."""
    if self.field_value_source == "VOLUME_GRID" and self.field_region_kind != "VOLUME_GRID":
        self.field_region_kind = "VOLUME_GRID"
    _request_sync(self, context)


def _request_particle_capacity(self, context):
    scene = getattr(context, "scene", None) if context is not None else None
    if scene is None:
        return
    try:
        from .blender import pending_settings

        pending_settings.update_particle_capacity_policy(scene)
    except Exception as exc:  # noqa: BLE001 - property callbacks must be safe
        scene.fluidsim.status = f"Particle capacity setting failed: {exc}"


def _request_output_refresh(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.OUTPUT)


def _view_surface_changed(self, context):
    if not _LIQUID_VIEW_SYNCING:
        if self.view_surface != self.show_surface:
            self.view_surface_overridden = True
        _request_output_refresh(self, context)


def _view_particles_changed(self, context):
    if not _LIQUID_VIEW_SYNCING:
        if self.view_particles != self.show_particles:
            self.view_particles_overridden = True
        _request_output_refresh(self, context)


def _show_whitewater_changed(self, context):
    """Shown whitewater is also drawn in Liquid Preview, so redraw it too."""
    _request_output_refresh(self, context)
    _redraw_liquid_preview(self, context)


def _gpu_particle_preview_changed(self, context):
    if not self.gpu_particle_preview:
        from .blender import gpu_particle_owner
        gpu_particle_owner.disable_preview(context, getattr(self, "id_data", None))


def _request_surface_refresh(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.SURFACE)


def _request_whitewater_refresh(self, context):
    from .blender.pending_settings import SceneUpdate

    _request_scene_update(context, SceneUpdate.WHITEWATER)


def _scene_for_mode_callback(self, context):
    """Resolve the Scene that owns this scene-level property group."""
    try:
        owner = getattr(self, "id_data", None)
    except ReferenceError:
        owner = None
    scene_type = getattr(bpy.types, "Scene", None)
    if scene_type is not None:
        try:
            if isinstance(owner, scene_type):
                return owner
        except TypeError:
            pass
    return getattr(context, "scene", None) if context is not None else None


def _on_live_changed(self, context):
    scene = _scene_for_mode_callback(self, context)
    if scene is None:
        return
    try:
        from .blender import playback

        playback.set_live_enabled(scene, bool(self.live))
    except Exception as exc:  # noqa: BLE001
        self.status = f"Live toggle failed: {exc}"


def _on_liquid_display_changed(self, context):
    try:
        from .blender import liquid_display
        liquid_display.mode_changed(self, context)
    except Exception as exc:  # noqa: BLE001
        self.status = f"Liquid display update failed: {exc}"


def _on_liquid_preview_changed(self, context):
    try:
        from .blender import liquid_display
        liquid_display.preview_changed(self, context)
    except Exception as exc:  # noqa: BLE001
        self.status = f"Liquid Preview toggle failed: {exc}"


def _redraw_liquid_preview(self, context):
    """Display-only change: redraw the viewport, never touch the solver."""
    try:
        from .blender.liquid_preview import handler

        handler.tag_redraw()
    except Exception:  # noqa: BLE001
        pass


def _on_cache_playback_changed(self, context):
    scene = _scene_for_mode_callback(self, context)
    if scene is None:
        return
    try:
        from .blender import playback

        playback.set_cache_playback_enabled(
            scene, bool(self.cache_playback_enabled))
    except Exception as exc:  # noqa: BLE001
        self.status = f"Cache playback toggle failed: {exc}"


# Blender retains pointers to dynamic EnumProperty strings; keep one module
# cache so the returned items stay alive.
_PRODUCT_PRESET_ITEMS = []

# Without a placeholder default, Blender shows the first discovered preset and it
# looks applied out of the box. Saved .blend files store the enum's integer value,
# which used to be the preset's list position, so presets keep numbers 0..n-1 and
# the placeholder takes a number outside that range.
PRODUCT_PRESET_NONE = "NONE"
PRODUCT_PRESET_NONE_NUMBER = 1_000_000
_PRODUCT_PRESET_PLACEHOLDER = (
    PRODUCT_PRESET_NONE, "Choose a liquid…", "No liquid chosen yet",
    "NONE", PRODUCT_PRESET_NONE_NUMBER,
)


def _product_preset_items(_self, _context):
    global _PRODUCT_PRESET_ITEMS
    try:
        from .presets.library import discover_presets, preset_diagnostics

        records = discover_presets()
        placeholder = _PRODUCT_PRESET_PLACEHOLDER
        skipped = preset_diagnostics()
        if skipped:
            # A broken user preset file is skipped, not fatal; say so where the
            # user looks for the preset that went missing.
            placeholder = placeholder[:2] + (
                placeholder[2] + ". " + "; ".join(skipped),) + placeholder[3:]
        items = [placeholder] + [
            (
                f"{record.source}:{record.preset.id}",
                record.preset.name,
                f"{record.preset.description} Cost: {record.preset.performance_cost}.",
                "NONE",
                number,
            )
            for number, record in enumerate(records)
        ]
    except Exception as exc:  # invalid user data must not break RNA drawing
        items = [
            _PRODUCT_PRESET_PLACEHOLDER,
            ("BUILTIN:preview_water", "Water", f"Preset scan failed: {exc}", "NONE", 0),
        ]
    _PRODUCT_PRESET_ITEMS = items
    return _PRODUCT_PRESET_ITEMS


# Object-level settings (sources / colliders / sinks)


def _mesh_object_poll(_settings, obj):
    return getattr(obj, "type", None) == "MESH"


def _point_input_poll(_settings, obj):
    return (getattr(obj, "type", None) in {"MESH", "POINTCLOUD"}
            or bool(getattr(obj, "particle_systems", None)))


def _volume_input_poll(_settings, obj):
    return getattr(obj, "type", None) == "VOLUME"


COLLIDER_BODY_TYPE_ITEMS = (
    ("STATIC", "Static",
     "Never moves. Read once at the start"),
    ("ANIMATED", "Animated",
     "Follows its keyframes and pushes the liquid"),
    ("DYNAMIC", "Dynamic",
     "Moved by the liquid: floats, sinks and tumbles"),
)


def _get_collider_body_type(self) -> int:
    if self.collider_dynamic:
        return 2
    return 0 if self.collider_static else 1


def _set_collider_body_type(self, value: int) -> None:
    # The two stored flags stay the source of truth so files saved before Body
    # Type existed (only collider_dynamic) read back unchanged.
    self.collider_dynamic = value == 2
    self.collider_static = value == 0


class FLUIDSIM_PG_object(bpy.types.PropertyGroup):
    role: EnumProperty(
        name="Role",
        description="What this object does in the simulation",
        items=[
            ("NONE", "None", "Not part of the simulation"),
            ("SOURCE", "Liquid Emitter", "Emit liquid"),
            ("COLLIDER", "Collider", "Obstacle (mesh SDF)"),
            ("SINK", "Liquid Sink", "Remove liquid"),
            ("FORCE", "Force Region", "Apply an analytic force to liquid"),
            ("FIELD", "Advanced Field Source",
             "Source pressure, scalar, vector, or staggered velocity fields without emitting liquid"),
        ],
        default="NONE",
        update=_update_object_role,
    )
    # Source shape settings.
    shape: EnumProperty(
        name="Shape", items=_items(SourceShapeShape), default="BOX",
        update=_request_sync,
        description=(
            "Shape of the emitter"
        ))
    use_mesh_shape: BoolProperty(
        name="Use Mesh", default=False,
        update=_request_sync,
        description="Legacy compatibility flag; use Geometry = Mesh")
    source_ui_schema_version: IntProperty(
        name="Source UI Schema", default=0, min=0,
        description="Non-destructive presentation schema marker")
    source_sampling_mode: EnumProperty(
        name="Source Fill Target",
        items=[
            ("INHERIT", "Inherit Simulation Sampling",
             "Use the global Liquid Sampling target"),
            ("MULTIPLIER", "Sampling Multiplier",
             "Multiply global Liquid Sampling without changing spatial resolution"),
            ("LEGACY_ABSOLUTE", "Legacy Absolute",
             "Preserve the source's saved Target Particles / Voxel value"),
        ],
        default="LEGACY_ABSOLUTE", update=_request_reset,
        description="Control source fill occupancy, not solver spatial resolution")
    source_sampling_multiplier: FloatProperty(
        name="Fill Multiplier", default=1.0, min=0.0, max=8.0,
        update=_request_reset,
        description="Multiply global Liquid Sampling for this source; zero disables liquid emission")
    source_region_kind: EnumProperty(
        name="Emission Region",
        items=[
            ("ANALYTIC", "Analytic Volume", "Use an analytic signed-distance region"),
            ("MESH_SOLID", "Mesh Solid Volume", "Fill a validated watertight mesh interior"),
            ("MESH_SHELL", "Mesh Surface Shell", "Emit from an explicit triangle shell"),
            ("POINTS", "Points / Particles", "Use owned point or particle input"),
            ("VOLUME_GRID", "Volume Grid", "Import named OpenVDB grids from a Blender Volume"),
        ],
        default="ANALYTIC", update=_request_sync,
        description="What geometry the liquid is emitted from")
    sink_region_kind: EnumProperty(
        name="Removal Region",
        items=[
            ("ANALYTIC", "Analytic Volume", "Remove liquid in an analytic region"),
            ("MESH_SOLID", "Mesh Solid Interior", "Remove liquid inside a watertight mesh"),
            ("MESH_SHELL", "Mesh Surface Shell", "Remove liquid in a mesh shell"),
            ("VOLUME_GRID", "Volume Grid Mask", "Remove liquid using an imported mask or SDF"),
        ],
        default="ANALYTIC", update=_request_sync,
        description="What geometry removes liquid")
    point_source_representation: EnumProperty(
        name="Point Representation",
        items=[
            ("DIRECT_APPEND", "Direct Append Once", "Append the owned input points once; not a volume fill"),
            ("RASTERIZED_REGION", "Rasterized Region", "Rasterize points into source leaves and top up occupancy"),
        ],
        default="DIRECT_APPEND", update=_request_reset,
        description="Add the points once, or fill a region around them")
    point_input_object: PointerProperty(
        name="Point Input", type=bpy.types.Object, poll=_point_input_poll,
        update=_request_sync,
        description="Object whose points emit liquid")
    point_rasterize_radius: FloatProperty(
        name="Rasterize Radius", default=0.1, min=0.0, subtype="DISTANCE",
        update=_request_sync,
        description="Size of the region around each point. Bigger joins points up")
    volume_input_object: PointerProperty(
        name="Volume Input", type=bpy.types.Object, poll=_volume_input_poll,
        update=_request_sync,
        description="Volume object (OpenVDB) to sample")
    volume_grid_type: EnumProperty(
        name="Volume Region", items=[
            ("FOG", "Fog / Mask", "Use a fog grid above the threshold"),
            ("SDF", "Signed Distance", "Use the inside of an SDF grid"),
        ], default="FOG", update=_request_sync,
        description="Use a fog grid above a threshold, or the inside of a distance grid")
    volume_mask_grid: StringProperty(
        name="Fog / Mask Grid", default="density", update=_request_sync,
        description="Name of the fog or mask grid to read")
    volume_sdf_grid: StringProperty(
        name="SDF Grid", default="surface", update=_request_sync,
        description="Name of the distance grid. Negative values count as inside")
    volume_scalar_grid: StringProperty(
        name="Scalar Grid", default="", update=_request_sync,
        description="Name of the grid to read field values from")
    volume_vector_grid: StringProperty(
        name="Vector Grid", default="", update=_request_sync,
        description="Name of the vector grid to read velocity from")
    volume_vector_x_grid: StringProperty(
        name="Vector X Grid", default="", update=_request_sync,
        description="Grid for the X part of velocity")
    volume_vector_y_grid: StringProperty(
        name="Vector Y Grid", default="", update=_request_sync,
        description="Grid for the Y part of velocity")
    volume_vector_z_grid: StringProperty(
        name="Vector Z Grid", default="", update=_request_sync,
        description="Grid for the Z part of velocity")
    volume_fog_threshold: FloatProperty(
        name="Fog Threshold", default=0.0, update=_request_sync,
        description="Lowest fog value that counts as inside. Higher keeps only dense parts")
    field_operation: EnumProperty(
        name="Target Field", items=[
            ("PRESSURE", "Pressure", "Source pressure before projection"),
            ("SCALAR", "Scalar / Temperature", "Source a scalar field after P2G"),
            ("VECTOR", "Vector Velocity", "Source a centered vector field after P2G"),
            ("STAGGERED_VELOCITY", "Staggered Velocity", "Source independent MAC face components"),
        ], default="PRESSURE", update=_request_sync,
        description="Which solver field this object writes. It never adds liquid")
    field_region_kind: EnumProperty(
        name="Field Region", items=[
            ("ANALYTIC", "Analytic Region", "Use this object's analytic region"),
            ("VOLUME_GRID", "Volume Grid", "Use named values from a Blender Volume"),
        ], default="ANALYTIC", update=_update_field_region_kind,
        description="Use this object's shape or a volume grid as the region")
    field_value_source: EnumProperty(
        name="Payload Source", items=[
            ("CONSTANT", "Constant", "Use the constant value below"),
            ("VOLUME_GRID", "Volume Grid", "Sample the named scalar or vector grid"),
        ], default="CONSTANT", update=_update_field_value_source,
        description="Use a fixed value or read values from a volume grid")
    field_scalar_value: FloatProperty(
        name="Field Value", default=1.0, update=_request_sync,
        description="Value written into the field")
    field_vector_value: FloatVectorProperty(
        name="Field Vector", size=3, default=(0.0, 0.0, 0.0),
        subtype="VELOCITY", update=_request_sync,
        description="Vector written into the field")
    field_amount: FloatProperty(
        name="Blend Amount", default=1.0, min=0.0, update=_request_sync,
        description="How strongly the value is applied. 0 is off")
    geometry_mode: EnumProperty(
        name="Region",
        items=[
            ("ANALYTIC", "Analytic",
             "Use one of the six analytic shapes",
             SourceGeometryMode.ANALYTIC.value),
            ("MESH", "Mesh",
             "Use evaluated mesh triangles",
             SourceGeometryMode.MESH.value),
        ],
        default=SourceGeometryMode.ANALYTIC.name,
        update=_update_geometry_mode,
        description="Exact simple shape, or the object's mesh",
    )
    mesh_object: PointerProperty(
        name="Mesh Object",
        type=bpy.types.Object,
        poll=_mesh_object_poll,
        update=_request_sync,
        description="Optional mesh object; empty uses this tagged object's mesh",
    )
    mesh_evaluation_mode: EnumProperty(
        # Applies to every evaluated input (mesh, points, volume, field), not
        # only meshes; the identifier is kept so saved files read back.
        name="Evaluation",
        items=_items(MeshEvaluationMode, {
            "FIRST_SIM_FRAME": (
                "Capture the input (mesh geometry, points, volume file and "
                "transform, or field placement) on the first simulated frame "
                "and retain it until reset"),
            "EVERY_SIM_FRAME": (
                "Reevaluate the input, including modifiers, transforms, "
                "animation, topology and VDB sequences, before every simulation frame"),
        }),
        default=MeshEvaluationMode.FIRST_SIM_FRAME.name,
        update=_request_reset,
        description="Read the mesh once, or every frame to follow animation (slower)",
    )
    mesh_surface_thickness: FloatProperty(
        name="Surface Band",
        default=0.0,
        min=0.0,
        subtype="DISTANCE",
        update=_request_sync,
        description="Thickness of the band around the mesh surface. 0 picks one cell",
    )
    sink_region_mode: EnumProperty(
        name="Sink Region",
        items=[
            ("SOLID", "Mesh Solid Interior",
             "Remove particles inside a validated watertight mesh",
             MeshSinkRegionMode.SOLID.value),
            ("SURFACE", "Mesh Surface Shell",
             "Remove particles only in the triangle shell",
             MeshSinkRegionMode.SURFACE.value),
        ],
        default=MeshSinkRegionMode.SOLID.name,
        update=_update_sink_region_mode,
        description="Remove liquid inside the mesh, or only near its surface",
    )
    mesh_error: StringProperty(name="Mesh Error", default="")
    source_mode: EnumProperty(
        name="Mode", items=_items(SourceShapeSourceMode), default="PARTICLES",
        update=_request_sync,
        description=(
            "Older setting. Particles adds liquid; Field writes a solver field instead"))
    emit_rate: FloatProperty(
        name="Legacy Density", default=8.0, min=0.0,
        max=float(_C.MAX_PARTICLES_PER_VOXEL), soft_max=32.0,
        update=_request_reset,
        description=(
            "Older files only: particles per cell for this source"))
    emission_mode: EnumProperty(
        name="Emission",
        items=_items(SourceEmissionMode, {
            "INITIAL_FILL": (
                "Fill the source region once on the first enabled step "
                "after Initialize/Reset"),
            "CONTINUOUS_INFLOW": (
                "Replenish the source region every substep while Enabled"),
        }),
        default=SourceEmissionMode.CONTINUOUS_INFLOW.name,
        update=_request_reset,
        description="Fill once at the start, or keep pouring")
    initial_velocity: FloatVectorProperty(
        name="Initial Velocity", size=3, default=(0.0, 0.0, 0.0), subtype="VELOCITY",
        update=_request_sync,
        description="Starting speed and direction of the new liquid")
    use_object_velocity: BoolProperty(
        name="Inherit Object Velocity", default=True,
        update=_request_sync,
        description="Add the object's own motion to the new liquid")
    blend_mode: EnumProperty(
        name="Blend", items=_items(BlendMode), default="REPLACE",
        update=_request_sync,
        description="How the value combines with what is already there")
    feather: FloatProperty(name="Feather", default=0.0, min=0.0,
                           subtype="DISTANCE", update=_request_sync)
    temperature: FloatProperty(
        name="Temperature", default=0.0, update=_request_sync,
        description="Temperature value carried by the new particles")
    viscosity: FloatProperty(
        name="Viscosity", default=0.0, min=0.0, update=_request_sync,
        description="Thickness carried by the new particles. Used when viscosity reads from particles")
    density: FloatProperty(
        name="Density Attribute", default=1.0, min=0.0,
        description="Density value carried by the new particles, for shading. Not mass",
        update=_request_sync)
    source_color: FloatVectorProperty(
        name="Source Color", size=4, subtype="COLOR",
        default=(0.1, 0.45, 1.0, 1.0), min=0.0, max=1.0,
        update=_request_sync,
        description="Set the persistent color assigned to particles emitted by this source")
    use_lifespan: BoolProperty(
        name="Use Lifespan", default=False, update=_request_sync,
        description="Remove particles after a random lifetime")
    life_min: FloatProperty(
        name="Life Min", default=2.0, min=0.0, update=_request_sync,
        description="Shortest particle lifetime, in seconds")
    life_max: FloatProperty(
        name="Life Max", default=4.0, min=0.0, update=_request_sync,
        description="Longest particle lifetime, in seconds")
    force_type: EnumProperty(
        name="Force Type", items=_items(SourceShapeForceType), default="OFF",
        update=_request_sync,
        description="Kind of push this region applies")
    force_strength: FloatProperty(
        name="Force Strength", default=1.0, update=_request_sync,
        description="How hard the region pushes. Negative reverses it")
    force_direction: FloatVectorProperty(
        name="Force Direction", size=3, default=(0.0, 0.0, 1.0),
        update=_request_sync,
        description="Direction of the push, or the spin axis")
    # Collider settings.
    collider_friction: FloatProperty(
        name="Friction", default=0.0, min=0.0, max=1.0,
        description="How much the liquid sticks to this object. 0 slides freely",
        update=_request_sync)
    collider_restitution: FloatProperty(
        name="Restitution", default=0.0, min=0.0, max=1.0,
        description="How much liquid bounces off. 0 is no bounce",
        update=_request_sync)
    allow_height_fill: BoolProperty(
        name="Fill Inside", default=False,
        update=_request_reset,
        description="Let Height Fill put liquid inside this mesh")
    transfer_velocity: BoolProperty(
        name="Transfer Velocity", default=True,
        update=_request_sync,
        description="Let this object's motion push the liquid")
    # Body type: Static / Animated (neither flag) / Dynamic. The enum is a view
    # of the two stored flags below.
    collider_body_type: EnumProperty(
        name="Body Type", items=COLLIDER_BODY_TYPE_ITEMS,
        get=_get_collider_body_type, set=_set_collider_body_type,
        description="Static stays put, Animated follows keys, Dynamic is moved by the liquid")
    collider_static: BoolProperty(
        name="Static", default=False, update=_request_reset,
        description="Never moves. Read once at the start")
    # Two-way rigid coupling (4.0): the liquid moves a Dynamic collider.
    collider_dynamic: BoolProperty(
        name="Dynamic", default=False, update=_request_reset,
        description="Let the liquid push, float and sink this object")
    collider_density: FloatProperty(
        name="Density", default=500.0, min=1.0, soft_max=5000.0,
        unit="NONE", update=_request_sync,
        description="Density in kg/m³. Water is 1000; lower floats, higher sinks")
    collider_drag: FloatProperty(
        name="Drag", default=1.0, min=0.0, soft_max=4.0, update=_request_sync,
        description="How fast the object slows in liquid")
    collider_initial_velocity: FloatVectorProperty(
        name="Initial Velocity", size=3, default=(0.0, 0.0, 0.0),
        subtype="VELOCITY", unit="VELOCITY", update=_request_reset,
        description="Starting speed of the object, in m/s")
    collider_lock_axes: BoolVectorProperty(
        name="Lock", size=6, default=(False,) * 6, update=_request_sync,
        description="Stop movement or rotation on chosen axes")
    enabled: BoolProperty(
        name="Enabled", default=True, update=_request_sync,
        description="Include this object in the simulation")
    source_status_severity: StringProperty(name="Source Status Severity", default="")
    source_status_code: StringProperty(name="Source Status Code", default="")
    source_status_message: StringProperty(name="Source Status", default="")
    source_status_emitted: IntProperty(name="Last Emitted", default=0, min=0)
    source_status_capacity_limited: BoolProperty(name="Capacity Limited", default=False)
    auto_inject_seed: BoolProperty(
        name="Auto Inject Seed",
        default=False,
        update=_request_reset,
        description=(
            "Add this object's points every time the simulation starts"
        ),
    )


# Scene-level settings


_OTHER_GROUP_FIELDS = {}


def _reject_other_group_write(own, other, name, where):
    """Raise when ``name`` is declared only on the other half of the split.

    Blender lets Python set any attribute on a PropertyGroup instance, so a
    1.x-style ``scene.fluidsim.voxel_size = 0.05`` would otherwise land on the
    Python wrapper, read back as if it worked, and never reach the solver.
    """
    fields = _OTHER_GROUP_FIELDS.get(own)
    if fields is None:
        fields = _OTHER_GROUP_FIELDS[own] = frozenset(
            set(getattr(other, "__annotations__", {}))
            - set(getattr(own, "__annotations__", {})))
    if name in fields:
        raise AttributeError(
            f"{name!r} is not a {own.__name__} setting; set it on {where}")


class FLUIDSIM_PG_scene(bpy.types.PropertyGroup):
    """Scene-scoped FluidSim state, bound to ``Scene.fluidsim``.

    Interface mode, the Quality tier, the domain designation, playback and
    cache plumbing, viewport/output presentation, and the read-only status
    mirrors. Solver settings live on :class:`FLUIDSIM_PG_domain`. The two
    classes are disjoint, so reading a domain setting off ``scene.fluidsim``
    raises instead of returning a stale value. The class that declares a
    setting owns it. ``presets.schema.SCENE_OWNED_SETTINGS`` is the bpy-free
    copy of this class's field set, and
    tests/runtime/test_pending_settings_registry.py pins the two equal. Writing
    a domain setting here raises too (see ``_reject_other_group_write``).
    """

    def __setattr__(self, name, value):
        _reject_other_group_write(
            FLUIDSIM_PG_scene, FLUIDSIM_PG_domain, name,
            "scene.fluidsim.domain_object.fluidsim_domain")
        super().__setattr__(name, value)

    # UI disclosure (presentation-only; never touches solver state)
    ui_mode: EnumProperty(
        name="Interface", items=UI_MODE_ITEMS, default="BASIC",
        description="Basic shows the everyday controls; Advanced shows everything")
    quality: EnumProperty(
        name="Quality", items=QUALITY_ITEMS, default="PREVIEW",
        update=_quality_changed,
        description="How fine the simulation is. Sized to your domain, so each tier looks the same at any scale")

    # Simulation
    live: BoolProperty(
        name="Live Simulation", default=False,
        update=_on_live_changed,
        description="Simulate while the timeline plays")
    max_frame_catchup: IntProperty(
        name="Max Catch-Up Frames", default=8, min=1, max=120,
        description=(
            "Most skipped frames the simulation will catch up on before it stops"))
    domain_object: PointerProperty(
        name="Domain", type=bpy.types.Object,
        update=_domain_object_changed,
        description="Object whose box is the simulation space")

    capacity_show_alternatives: BoolProperty(
        name="Show Capacity Alternatives", default=False,
        options={"SKIP_SAVE"},
        description="Expand lower-priority resolution and domain alternatives")

    # Viewport display / output
    liquid_view_mode: EnumProperty(
        name="Render Outputs",
        items=LIQUID_VIEW_ITEMS,
        default="SURFACE",
        update=_apply_liquid_view_mode,
        description="Which liquid outputs appear in the render. Independent of Viewport",
    )
    show_surface: BoolProperty(
        name="Render Surface", default=True, update=_sync_liquid_view_mode,
        description="Include the liquid mesh in the render")
    show_particles: BoolProperty(
        name="Render Particles", default=False, update=_sync_liquid_view_mode,
        description="Include liquid particles in the render")
    view_surface: BoolProperty(
        name="Show Surface", default=True, update=_view_surface_changed,
        description="Show the liquid mesh in the 3D view")
    view_particles: BoolProperty(
        name="Show Particles", default=False, update=_view_particles_changed,
        description="Show liquid particles in the 3D view")
    view_surface_overridden: BoolProperty(
        name="Surface Eye Set Separately", default=False, options={"HIDDEN"},
        description="Internal: the surface eye was changed on its own")
    view_particles_overridden: BoolProperty(
        name="Particles Eye Set Separately", default=False, options={"HIDDEN"},
        description="Internal: the particles eye was changed on its own")
    show_whitewater: BoolProperty(
        name="Show Whitewater", default=True, update=_show_whitewater_changed,
        description="Show foam, spray and bubbles in the 3D view and render")
    gpu_particle_preview: BoolProperty(
        name="GPU Particle Preview", default=False, update=_gpu_particle_preview_changed,
        description="Use the GPU texture preview for live liquid particles when available")
    particle_display_fraction: FloatProperty(
        name="Display Fraction", default=1.0, min=0.01, max=1.0,
        update=_request_output_refresh,
        description="Share of particles drawn in the 3D view")
    particle_display_scale: FloatProperty(
        name="Display Scale", default=1.0, min=0.05, soft_max=4.0,
        update=_request_output_refresh,
        description="Size of particles in the 3D view")
    surface_attribute_mode: EnumProperty(
        name="Surface Attribute",
        items=LIQUID_ATTR_ITEMS,
        default="NONE",
        update=_request_output_refresh,
        description="Color the liquid surface by a simulation attribute",
    )
    particle_attribute_mode: EnumProperty(
        name="Particle Attribute",
        items=PARTICLE_ATTR_ITEMS,
        default="NONE",
        update=_request_output_refresh,
        description="Color liquid particles by a simulation attribute",
    )
    whitewater_attribute_mode: EnumProperty(
        name="Whitewater Attribute",
        items=WHITEWATER_ATTR_ITEMS,
        default="NONE",
        update=_request_output_refresh,
        description="Color whitewater particles by a simulation attribute",
    )
    whitewater_output_mode: EnumProperty(
        name="Whitewater Outputs",
        items=WHITEWATER_OUTPUT_ITEMS,
        default="COMBINED",
        update=_request_output_refresh,
        description="Choose the fast combined pool, separate typed outputs, or both",
    )
    whitewater_display_scale: FloatProperty(
        name="Whitewater Scale", default=1.0, min=0.05, soft_max=4.0,
        update=_request_output_refresh,
        description="Size of whitewater points in the 3D view")
    whitewater_display_fraction: FloatProperty(
        name="Display Fraction", default=1.0, min=0.01, max=1.0,
        update=_request_output_refresh,
        description="Share of whitewater points drawn in the 3D view")
    surface_material: PointerProperty(
        name="Surface Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Material for the liquid mesh")
    particle_material: PointerProperty(
        name="Particle Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Material for liquid particles")
    whitewater_material: PointerProperty(
        name="Whitewater Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Material for foam, spray and bubbles")
    foam_material: PointerProperty(
        name="Foam Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Select the material assigned to the separate foam output")
    bubble_material: PointerProperty(
        name="Bubble Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Select the material assigned to the separate bubble output")
    spray_material: PointerProperty(
        name="Spray Material", type=bpy.types.Material,
        update=_request_output_refresh,
        description="Select the material assigned to the separate spray output")
    output_collection_name: StringProperty(
        name="Output Collection", default="FluidSim Output",
        update=_request_output_refresh,
        description="Collection that holds the generated objects")

    # Guided setup / product presets
    setup_mode: EnumProperty(
        name="Setup Mode",
        items=(
            ("QUICK_LIQUID", "Quick Liquid", "Selected mesh becomes an initial-fill liquid emitter"),
            ("QUICK_CONTAINER", "Quick Container", "Selected mesh becomes a collider/container with a height fill"),
            ("QUICK_VISCOUS", "Quick Viscous Liquid", "Selected mesh becomes a thick-liquid emitter"),
            ("ADD_COLLIDER", "Add Collider", "Tag selected meshes as colliders"),
            ("ADD_INFLOW", "Add Inflow", "Tag selected meshes as continuous liquid inflows"),
            ("ADD_OUTFLOW", "Add Outflow", "Tag selected meshes as liquid sinks"),
        ),
        default="QUICK_LIQUID",
        description="Choose the selected-object setup transaction",
    )
    product_preset: EnumProperty(
        name="Liquid",
        items=_product_preset_items,
        default=PRODUCT_PRESET_NONE_NUMBER,
        description="What the liquid behaves like. Press Apply to use it",
    )
    active_preset_id: StringProperty(
        name="Active Preset",
        default="",
        description="Identifier of the last successfully applied product preset",
    )

    # Production bake
    cache_format: EnumProperty(
        name="Cache Format",
        # The "V2" identifier is kept so saved .blend files still resolve; the
        # bake writes cache format v3.
        items=(("V2", "Resumable Cache", "Transactional frame cache with deterministic restart checkpoints"),),
        default="V2",
        description="Choose the on-disk cache layout used for production bakes",
    )
    bake_start: IntProperty(
        name="Bake Start", default=1, min=-1048574, max=1048574,
        description="First production-bake frame",
    )
    bake_end: IntProperty(
        name="Bake End", default=250, min=-1048574, max=1048574,
        description="Last production-bake frame",
    )
    checkpoint_interval: IntProperty(
        name="Checkpoint Interval", default=1, min=1, max=100,
        description="Checkpoint cadence; production bakes commit one restart checkpoint per frame",
    )
    bake_status: EnumProperty(
        name="Bake Status",
        items=tuple((value, value.title(), "") for value in (
            "IDLE", "PREFLIGHT", "INITIALIZING", "RUNNING", "CANCELLING",
            "CANCELLED", "COMPLETE", "FAILED",
        )),
        default="IDLE",
        options={"SKIP_SAVE"},
        description="Latest measured production-bake lifecycle state",
    )
    bake_progress: FloatProperty(
        name="Bake Progress", default=0.0, min=0.0, max=1.0,
        subtype="FACTOR", options={"SKIP_SAVE"},
        description="Latest measured fraction of the production bake completed",
    )
    bake_message: StringProperty(
        name="Bake Message", default="", options={"SKIP_SAVE"},
        description="Most recent status or error message reported by the production bake",
    )
    show_overlay: BoolProperty(
        name="Viewport HUD", default=True,
        update=_request_output_refresh,
        description="Show simulation stats in the 3D view")
    liquid_display_mode: EnumProperty(
        name="Viewport", items=(("PREVIEW", "Liquid Preview", "Draw the particles as a smooth liquid"),
                                ("SURFACE", "Outputs", "Show the surface and/or particles whose eye is on"),
                                ("OFF", "Off", "Show no liquid in the 3D view; rendering is unaffected")),
        default="SURFACE", update=_on_liquid_display_changed,
        description="What the 3D view shows: a smooth preview, the outputs, or nothing")
    liquid_preview_enabled: BoolProperty(
        name="Liquid Preview", default=False,
        update=_on_liquid_preview_changed,
        description="Draw particles as a smooth liquid in the 3D view. View only")
    liquid_preview_scale: FloatProperty(
        name="Preview Resolution", default=0.5, min=0.1, max=1.0,
        subtype="FACTOR", update=_redraw_liquid_preview,
        description="Sharpness of the liquid preview. Higher costs more GPU time")
    liquid_preview_radius_multiplier: FloatProperty(
        name="Preview Radius", default=2.0, min=0.25, max=8.0,
        update=_redraw_liquid_preview,
        description="Blob size in the preview. Higher looks smoother and fuller")
    liquid_preview_absorption: FloatVectorProperty(
        name="Absorption Color", subtype="COLOR", size=3,
        default=(0.25, 0.6, 0.75), min=0.0, max=1.0,
        update=_redraw_liquid_preview,
        description="Colour seen through deep liquid in the preview")
    liquid_preview_whitewater: BoolProperty(
        name="Preview Whitewater", default=True,
        update=_redraw_liquid_preview,
        description="Also draw foam and spray in the preview")
    deck_shown: BoolProperty(
        name="Liquid Deck", default=True,
        update=_deck_shown_changed,
        description="Show the Liquid Deck controls in the 3D view")
    deck_stage: EnumProperty(
        name="Deck Stage",
        items=(
            ("SETUP", "Setup", "Radial wheel offers scene setup actions"),
            ("SIMULATE", "Simulate", "Radial wheel offers transport and physics actions"),
            ("LOOK", "Look", "Radial wheel offers surface, whitewater and display actions"),
            ("BAKE", "Bake", "Radial wheel offers bake, cache and export actions"),
        ),
        default="SETUP",
        description="Choose which actions the radial wheel offers")
    report_path: StringProperty(
        name="Report Path", subtype="FILE_PATH", default="//fluidsim_report.json",
        description="Where reports are saved")
    benchmark_frames: IntProperty(
        name="Benchmark Frames", default=24, min=4, max=500,
        description="How many frames a benchmark measures")
    benchmark_baseline: StringProperty(
        name="Baseline", subtype="FILE_PATH", default="//fluidsim_benchmark.json",
        description="Earlier timings to compare against")

    # Cache (optional, supplemental only)
    cache_enabled: BoolProperty(
        name="Enable Cache", default=False,
        description="Save frames to the cache while playing")
    cache_path: StringProperty(
        name="Cache Path", subtype="DIR_PATH", default="//fluidsim_cache/",
        description="Folder for cache files")
    cache_compress: BoolProperty(
        name="Compress Cache", default=False,
        description="zlib-compress cache frames (smaller files, much slower "
                    "writes during playback)")
    cache_playback_enabled: BoolProperty(
        name="Cache Playback",
        default=False,
        update=_on_cache_playback_changed,
        description="Play saved cache frames instead of simulating")
    cache_use_custom_range: BoolProperty(
        name="Custom Cache Range",
        default=False,
        description="Use your own start and end frames for the cache")
    cache_frame_start: IntProperty(
        name="Start",
        default=1,
        min=0,
        description="First cache frame")
    cache_frame_end: IntProperty(
        name="End",
        default=250,
        min=0,
        description="Last cache frame")

    # Status mirrors (read-only UI feedback)
    status: StringProperty(
        name="Status", default="Solver not initialized",
        description="Latest measured solver lifecycle status reported for this domain")
    stat_particles: IntProperty(
        default=0,
        description="Latest measured count of active liquid particles in the solver")
    stat_voxels: IntProperty(
        default=0,
        description="Latest measured count of active sparse-grid voxels in the solver")
    stat_liquid_voxels: IntProperty(
        default=0,
        description="Grid cells that hold liquid")
    stat_whitewater: IntProperty(
        default=0,
        description="Latest measured count of active whitewater (foam/bubble/spray) particles")
    stat_whitewater_foam: IntProperty(
        default=0,
        description="Latest measured count of active foam particles")
    stat_whitewater_bubbles: IntProperty(
        default=0,
        description="Latest measured count of active bubble particles")
    stat_whitewater_spray: IntProperty(
        default=0,
        description="Latest measured count of active spray particles")
    stat_whitewater_invalid_types: IntProperty(
        default=0,
        description="Latest measured count of whitewater particles with an unrecognized type classification")
    stat_whitewater_required: IntProperty(
        default=0,
        description="Latest measured count of whitewater particles the solver requested to spawn this step")
    stat_whitewater_admitted: IntProperty(
        default=0,
        description="Latest measured count of requested whitewater particles actually admitted within capacity")
    stat_whitewater_dropped: IntProperty(
        default=0,
        description="Whitewater particles skipped because the pool was full")
    stat_whitewater_policy: StringProperty(
        default="FIXED_CAPACITY_DETERMINISTIC_DROPS",
        description="Name of the policy currently governing whitewater admission when capacity is exceeded")
    stat_whitewater_status: StringProperty(
        default="OK",
        description="Latest measured whitewater admission health status")
    stat_step_ms: FloatProperty(
        default=0.0,
        description="Most recent solver step time in milliseconds")
    stat_substeps: IntProperty(
        default=0,
        description="Latest measured number of substeps taken on the most recent frame")
    stat_cfl_clamped: BoolProperty(
        default=False,
        description="Latest measured indicator that the CFL-driven substep count was clamped by Max Substeps")
    stat_capillary_dt: FloatProperty(
        default=0.0,
        description="Latest measured stable timestep required by surface-tension capillary wave stability")
    stat_capillary_substeps_required: IntProperty(
        default=1,
        description="Latest measured number of substeps required to satisfy capillary wave stability")
    stat_capillary_clamped: BoolProperty(
        default=False,
        description="Surface tension wanted more substeps than Max Substeps allows")
    stat_substep_limiter: StringProperty(
        default="MINIMUM",
        description="What set the last substep count")
    stat_surface_tension_active_voxels: IntProperty(
        default=0,
        description="Latest measured count of voxels with active surface-tension forces")
    stat_surface_tension_max_curvature: FloatProperty(
        default=0.0,
        description="Latest measured maximum surface curvature used by surface tension")
    stat_surface_tension_max_acceleration: FloatProperty(
        default=0.0,
        description="Latest measured maximum acceleration applied by surface tension")
    stat_surface_tension_temporary_bytes: IntProperty(
        default=0,
        description="Latest measured temporary VRAM, in bytes, allocated for surface-tension computation")
    stat_surface_tension_submission_ms: FloatProperty(
        default=0.0,
        description="Most recent GPU submission time in milliseconds for surface-tension computation")
    stat_surface_tension_status: StringProperty(
        default="DISABLED",
        description="Latest measured surface-tension computation health status")
    stat_surface_tension_message: StringProperty(
        default="",
        description="Most recent status or error message reported by surface-tension computation")
    stat_native_solver_message: StringProperty(
        default="",
        description="Why a solve used the slower fallback, if it did")
    stat_learned_guess_message: StringProperty(
        default="",
        description="State of the learned pressure guess")


# Domain-level settings


def _domain_longest_axis(group) -> float:
    """Longest world-space AABB edge of the domain object that owns ``group``.

    Mirrors ``blender.solver_settings.domain_bounds`` (``matrix_world`` applied to
    ``bound_box``) and falls back to the default domain box with no object or a
    zero-size one (an empty mesh), so the derived voxel size never becomes 0.
    """
    import math

    from .blender.solver_settings import DEFAULT_DOMAIN_MAX, DEFAULT_DOMAIN_MIN

    default = max(hi - lo for lo, hi in zip(DEFAULT_DOMAIN_MIN, DEFAULT_DOMAIN_MAX))
    obj = getattr(group, "id_data", None)
    corners = getattr(obj, "bound_box", None)
    matrix = getattr(obj, "matrix_world", None)
    if corners is None or matrix is None:
        return default
    from mathutils import Vector

    world = [matrix @ Vector(corner) for corner in corners]
    longest = max(
        max(getattr(c, axis) for c in world) - min(getattr(c, axis) for c in world)
        for axis in ("x", "y", "z"))
    return longest if math.isfinite(longest) and longest > 0.0 else default


def _get_voxel_size(self) -> float:
    from .sim.quality_contract import voxel_size_for_divisions

    return voxel_size_for_divisions(
        self.resolution_divisions, _domain_longest_axis(self))


def _set_voxel_size(self, value) -> None:
    from .sim.quality_contract import divisions_for_voxel_size

    # A set= callback bypasses the property's min, so clamp here: zero or a
    # negative size would raise, and a tiny one would ask for absurd divisions.
    self.resolution_divisions = divisions_for_voxel_size(
        max(float(value), _MIN_VOXEL_SIZE), _domain_longest_axis(self))


_MIN_VOXEL_SIZE = 1.0e-4


class FLUIDSIM_PG_domain(bpy.types.PropertyGroup):
    """Per-domain solver settings, bound to ``Object.fluidsim_domain``.

    Everything the solver consumes: resolution, particles, forces, pressure,
    viscosity, surface tension, surface/whitewater generation, height fill and
    the production attribute inventory. Read these through
    ``scene_access.active_domain_settings(scene)``, never off ``scene.fluidsim``.
    """

    def __setattr__(self, name, value):
        _reject_other_group_write(
            FLUIDSIM_PG_domain, FLUIDSIM_PG_scene, name, "scene.fluidsim")
        super().__setattr__(name, value)

    time_scale: FloatProperty(
        name="Time Scale", default=1.0, min=0.0, soft_max=4.0,
        update=_request_live,
        description="Speed of simulated time. Below 1 is slow motion, 0 freezes")
    cfl: FloatProperty(
        name="CFL", default=1.0, min=0.1, soft_max=5.0,
        update=_request_live,
        description="Step size target. Lower is steadier but slower")
    min_substeps: IntProperty(
        name="Min Substeps", default=1, min=1, max=16,
        update=_request_live,
        description="Fewest steps per frame")
    max_substeps: IntProperty(
        name="Max Substeps", default=4, min=1, max=32,
        update=_request_live,
        description="Most steps per frame. Fast or thick liquid needs more")
    gravity: FloatVectorProperty(
        name="Gravity", size=3, default=(0.0, 0.0, -9.81), subtype="ACCELERATION",
        update=_request_live,
        description="Custom gravity, used when Scene Gravity is off")
    use_scene_gravity: BoolProperty(
        name="Use Scene Gravity", default=True, update=_request_live,
        description="Enable to use the scene gravity vector; disable to use the custom Gravity value below")

    # Domain / sparse grid
    resolution_divisions: IntProperty(
        name="Resolution", default=64, min=8, soft_min=16, soft_max=512,
        update=_request_rebuild,
        description="Cells across the longest side of the domain. Higher is finer and slower")
    voxel_size: FloatProperty(
        name="Cell Size", default=0.05, min=_MIN_VOXEL_SIZE, precision=4, subtype="DISTANCE",
        get=_get_voxel_size, set=_set_voxel_size,
        description="Size of one cell. Set from Resolution and the domain size")
    leaf_capacity: IntProperty(
        name="Leaf Capacity", default=8192, min=64, max=262144,
        update=_request_rebuild,
        description="Starting room for the liquid region. Grows on its own")
    topology_expand: IntProperty(
        name="Topology Expand", default=1, min=0, max=4,
        update=_request_reset,
        description="Extra room kept around the liquid. More is safer but uses more memory")
    open_boundaries: BoolProperty(
        name="Open Boundaries", default=False,
        update=_request_reset,
        description="Remove liquid that leaves the domain instead of keeping it in")
    domain_sdf_walls: BoolProperty(
        name="Solid Walls", default=True,
        update=_request_reset,
        description="Treat the domain edges as solid walls")

    # Particles
    max_particles: IntProperty(
        name="Particle Reserve", default=2_000_000, min=1024,
        max=50_000_000, update=_request_particle_capacity,
        description=(
            "Particle room reserved at the start. Grows when Auto Grow is on"
        ))
    auto_grow_particles: BoolProperty(
        name="Auto Grow", default=True,
        update=_request_particle_capacity,
        description=(
            "Make more particle room when the liquid needs it"
        ))
    particle_growth_failure_policy: EnumProperty(
        name="If Growth Cannot Proceed",
        items=(
            ("DEFER", "Continue and Defer Emission",
             "Keep playback running, leave the source armed, and retry its whole batch later"),
            ("PAUSE", "Pause Live, Preserve Solver",
             "Stop playing but keep the simulation as it is"),
        ),
        default="DEFER", update=_request_particle_capacity,
        description="Choose how a source behaves when guarded particle growth cannot allocate safely")
    particles_per_voxel: IntProperty(
        name="Particles/Cell", default=8, min=0, max=_C.MAX_PARTICLES_PER_VOXEL,
        update=_request_reset,
        description="How many particles fill one cell. Needs a Reset")
    sample_type: EnumProperty(
        name="Transfer", items=_items(ParticleSampleType), default="FLIP",
        update=_request_live,
        description="How motion moves between particles and grid. FLIP is lively, PIC is calm")
    flip_ratio: FloatProperty(
        name="FLIP Ratio", default=0.97, min=0.0, max=1.0,
        update=_request_live,
        description="Higher keeps more splashy motion; lower is calmer and smoother")
    trace_mode: EnumProperty(
        name="Trace", items=_items(TraceMode), default="RK3",
        update=_request_live,
        description="How carefully particles follow the flow. RK3 is most accurate")
    relax_enabled: BoolProperty(
        name="Relax Particles", default=True, update=_request_live,
        description="Spread out clumped particles each step")
    relax_strength: FloatProperty(
        name="Relax Strength", default=0.5, min=0.0, max=1.0,
        update=_request_live,
        description="How strongly clumps are spread out")
    relax_mode: EnumProperty(
        name="Relax Mode", items=_items(RelaxMode),
        default="LOCAL_VOXEL", update=_request_live,
        description="Check only the same cell, or neighbour cells too (smoother, slower)")
    max_speed: FloatProperty(
        name="Max Speed", default=0.0, min=0.0, unit="VELOCITY",
        update=_request_live,
        description="Speed limit for liquid, in m/s")
    limit_behavior: EnumProperty(
        name="Limit Behavior", items=_items(LimitBehavior), default="MAINTAIN",
        update=_request_live,
        description="What happens to liquid faster than Max Speed")
    limit_percent: FloatProperty(
        name="Limit Percent", default=0.5, min=0.0, max=1.0,
        update=_request_live,
        description="How much extra speed is removed. Higher damps more; lower keeps more")

    # Global forces
    directional_force: FloatVectorProperty(
        name="Directional Acceleration", size=3, default=(0.0, 0.0, 0.0),
        subtype="ACCELERATION", update=_request_live,
        description="Constant push applied to all liquid")
    omnidirectional_force_center: FloatVectorProperty(
        name="Center", size=3, default=(0.0, 0.0, 0.0),
        update=_request_live,
        description="Centre point of the push or pull")
    omnidirectional_force_strength: FloatProperty(
        name="Radial Acceleration", default=0.0, update=_request_live,
        description="Push away (positive) or pull in (negative) from the centre")
    omnidirectional_force_radius: FloatProperty(
        name="Radius", default=1.0, min=0.001, subtype="DISTANCE",
        update=_request_live,
        description="Reach of the push or pull")
    force_diffusion: FloatProperty(
        name="Velocity Diffusion", default=0.0, min=0.0, max=1.0,
        update=_request_live,
        description="Smooth out the flow. Higher damps motion more")
    dissipation_enabled: BoolProperty(
        name="Dissipate Particle Attribute", default=False,
        update=_request_live,
        description="Fade a particle value toward a target over time")
    dissipation_attribute: EnumProperty(
        name="Attribute",
        items=[
            ("temperature", "Temperature", "Decay particle temperature toward the target value"),
            ("viscosity", "Viscosity", "Decay particle viscosity toward the target value"),
            ("density", "Density", "Decay particle density toward the target value"),
        ],
        default="temperature", update=_request_live,
        description="Which particle value fades")
    dissipation_rate: FloatProperty(
        name="Rate", default=0.0, min=0.0,
        update=_request_live,
        description="How fast it fades")
    dissipation_target: FloatProperty(
        name="Target", default=0.0, update=_request_live,
        description="Value it fades toward")
    attraction_enabled: BoolProperty(
        name="Stick to Colliders", default=False,
        update=_request_live,
        description="Pull liquid toward colliders and walls")
    attraction_strength: FloatProperty(
        name="Attraction Strength", default=0.0, update=_request_live,
        description="How strongly liquid is pulled to surfaces")
    attraction_max_distance: FloatProperty(
        name="Attraction Distance", default=1.0, min=0.001,
        subtype="DISTANCE", update=_request_live,
        description="How far from a surface the pull reaches")
    count_stiffness: FloatProperty(
        name="Count Stiffness", default=0.0, min=0.0, soft_max=4.0,
        update=_request_live,
        description="Push crowded particles apart")

    # Pressure
    pressure_solver: EnumProperty(
        name="Solver", items=_items(ProjectNonDivergentSolver), default="PCG",
        update=_request_live,
        description="Solver that keeps the liquid from compressing. PCG is usually faster")
    pressure_iterations: IntProperty(
        name="Iterations", default=200, min=1, max=4000,
        update=_request_live,
        description="Most pressure solver steps. More keeps volume better but costs time")
    pressure_tolerance: FloatProperty(
        name="Tolerance", default=1.0e-5, min=0.0, precision=8,
        update=_request_live,
        description="Accuracy target for the pressure solve. Lower is more exact")
    # Default is MULTIGRID since 4.0: Jacobi settles a 2 m column about 6% low
    # (tests/solver/test_hydrostatic_column.py). Files saved earlier keep
    # Jacobi; see blender/file_compat.py, migrate_domain_preconditioner.
    pressure_preconditioner: EnumProperty(
        name="Preconditioner",
        items=[
            ("JACOBI", "Jacobi", "Cheapest per step, needs more steps on big domains"),
            ("MULTIGRID", "Multigrid", "Fewer, costlier steps. Best for big or deep domains"),
        ],
        default="MULTIGRID", update=_request_live,
        description="Speeds up the pressure solve. Multigrid suits big or deep domains")
    # Off by default: no trained weights ship because the 4.0 ship gate
    # (docs/specs/4.0/SPEC-learned-pressure-guess.md) was not met, so turning
    # it on falls back to a zero guess. Drawn under PCG so every setting is
    # reachable; see docs/RELEASE_4_0_STATUS.md for the measured numbers.
    pressure_learned_guess: BoolProperty(
        name="Learned Guess", default=False, update=_request_reset,
        description="Start pressure from a learned guess. Often faster. Changing it resets the solver")
    pressure_threshold: FloatProperty(
        name="Threshold", default=0.0, min=0.0, max=1.0,
        update=_request_live,
        description="Drop pressure values below this share of the range")

    # Viscosity
    viscosity_enabled: BoolProperty(
        name="Viscosity", default=False, update=_request_live,
        description="Make the liquid thick, like honey or paint")
    viscosity_solver: EnumProperty(
        name="Solver", items=_items(ViscositySolver), default="PCG",
        update=_request_live,
        description="Solver for thickness. PCG is usually faster")
    viscosity_constant: FloatProperty(
        name="Thickness", default=0.05, min=0.0, soft_max=100.0,
        update=_request_live,
        description="How thick the liquid is (m²/s). 0 is water-thin")
    viscosity_from_particles: BoolProperty(
        name="From Particles", default=False,
        update=_request_live,
        description="Read thickness from each source instead of one value")
    viscosity_iterations: IntProperty(
        name="Iterations", default=_C.DEFAULT_VISCOSITY_ITERATIONS,
        min=1, max=1000,
        update=_request_live,
        description="Most thickness solver steps")
    viscosity_tolerance: FloatProperty(
        name="Tolerance", default=1.0e-4, min=0.0, precision=8,
        update=_request_live,
        description="Accuracy target for the thickness solve")

    # Surface tension
    surface_tension_enabled: BoolProperty(
        name="Surface Tension", default=False, update=_request_reset,
        description="Pull the surface tight, forming drops and beads. Needs a Reset")
    surface_tension_coefficient: FloatProperty(
        name="Coefficient", default=0.072, min=0.0, soft_max=1.0,
        precision=5, update=_request_live,
        description="Strength in N/m. Water is about 0.072")
    surface_tension_density: FloatProperty(
        name="Liquid Density", default=1000.0, min=1.0e-6,
        soft_min=1.0, soft_max=5000.0, update=_request_live,
        description="Liquid density in kg/m³ used by surface tension")
    surface_tension_band_voxels: FloatProperty(
        name="Force Band", default=1.5, min=0.5, max=8.0,
        update=_request_live,
        description="Width of the surface band the force acts in, in cells")
    surface_tension_safety: FloatProperty(
        name="Timestep Safety", default=0.5, min=0.05, max=1.0,
        update=_request_live,
        description="Step size safety. Lower is steadier but slower")
    surface_tension_smoothing_iterations: IntProperty(
        name="Normal Smoothing", default=1, min=0, max=8,
        update=_request_live,
        description="Smooth the surface direction. More is calmer, less detailed")

    # Clear dye color mixing
    species_enabled: BoolProperty(
        name="Color Mixing", default=False, update=_request_reset,
        description="Let source colours mix on the GPU. Needs a Reset")
    species_mixing_rate: FloatProperty(
        name="Mixing Strength", default=8.0, min=0.0, soft_max=40.0,
        update=_request_live,
        description="How fast nearby colours blend. 0 keeps them apart")

    # Narrow-band particles (Setup stage; solver support lands in a later stop)
    narrow_band_enabled: BoolProperty(
        name="Narrow Band", default=False, update=_request_reset,
        description="Keep particles only near the surface. Much faster for deep water")
    narrow_band_voxels: FloatProperty(
        name="Band Width", default=3.0, min=1.0, soft_min=2.0, soft_max=6.0,
        update=_request_reset,
        description="Depth below the surface that keeps particles, in cells")

    # Surface
    surface_enabled: BoolProperty(
        name="Surface", default=True,
        update=_request_surface_refresh,
        description="Build a liquid mesh")
    particle_radius_scale: FloatProperty(
        name="Particle Radius", default=1.2, min=0.5, soft_max=4.0,
        update=_request_surface_refresh,
        description="Size of each particle in the mesh. Higher fills gaps")
    surface_splat_radius: IntProperty(
        name="Splat Radius", default=2, min=1, max=16,
        update=_request_surface_refresh,
        description=(
            "Particle reach in cells. Higher fills gaps but costs GPU work; lower keeps detail"))
    surface_resolution_mode: EnumProperty(
        name="Resolution Mode", items=_items(SurfaceResolutionMode),
        default="SIMULATION", update=_request_surface_refresh,
        description="Mesh detail: same as the simulation, a multiple of it, or a set size")
    surface_resolution_multiplier: FloatProperty(
        name="Resolution Multiplier", default=2.0, min=0.25, soft_max=4.0, max=8.0,
        update=_request_surface_refresh,
        description="Mesh detail compared with the simulation grid. Higher is finer")
    surface_voxel_size: FloatProperty(
        name="Surface Voxel Size", default=0.0, min=0.0, soft_max=1.0,
        precision=5, subtype="DISTANCE", update=_request_surface_refresh,
        description="Mesh cell size in Custom mode. Smaller is finer")
    surface_leaf_capacity_scale: FloatProperty(
        name="Leaf Capacity Scale", default=8.0, min=1.0, soft_max=16.0, max=128.0,
        update=_request_surface_refresh,
        description=(
            "Starting room for fine mesh leaves. Higher covers more; lower saves memory"))
    surface_max_dense_dim: IntProperty(
        name="Max Dense Dim", default=512, min=32, max=2048,
        update=_request_surface_refresh,
        description=(
            "Largest mesh block per axis. Higher allows bigger surfaces; lower saves memory"))
    surface_update_cadence: EnumProperty(
        name="Update Cadence", items=_items(SurfaceUpdateCadence),
        default="FRAME", update=_request_surface_refresh,
        description="When the mesh is rebuilt")
    live_surface_publish_cadence: IntProperty(
        name="Live Surface Every", default=1, min=1, max=8,
        update=_request_surface_refresh,
        description=("Update the mesh every N frames while playing. 1 is every frame"))
    surface_build_lowres_sdf: BoolProperty(
        name="Keep Sim Surface Field", default=False,
        update=_request_surface_refresh,
        description="Also keep the coarse surface field next to a finer mesh")
    surface_filter_type: EnumProperty(
        name="Filter", items=_items(SdfFilterType), default="BOX",
        update=_request_surface_refresh,
        description="Operation of the first clean-up pass")
    surface_filter_iterations: IntProperty(
        name="Filter Iterations", default=0, min=0, max=16,
        update=_request_surface_refresh,
        description="Passes of the first clean-up filter. 0 skips it")
    surface_filter_strength: FloatProperty(
        name="Filter Strength", default=0.7, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description="Strength of each filter pass")
    surface_dilate_iterations: IntProperty(
        name="Dilate Iterations", default=0, min=0, max=16,
        update=_request_surface_refresh,
        description="Passes that grow the surface. 0 skips")
    surface_dilate_strength: FloatProperty(
        name="Dilate Strength", default=1.0, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description="How much each pass grows the surface")
    surface_erode_iterations: IntProperty(
        name="Erode Iterations", default=0, min=0, max=16,
        update=_request_surface_refresh,
        description="Passes that shrink the surface. 0 skips")
    surface_erode_strength: FloatProperty(
        name="Erode Strength", default=1.0, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description="How much each pass shrinks the surface")
    surface_smooth_type: EnumProperty(
        name="Smooth Type", items=SURFACE_SMOOTH_ITEMS,
        default="BOX", update=_request_surface_refresh,
        description="Box is quick; Mean Curvature keeps shape better")
    surface_smooth_iterations: IntProperty(
        name="Smooth Iterations", default=1, min=0, max=16,
        update=_request_surface_refresh,
        description="Smoothing passes. More is softer, less detailed")
    surface_smooth_strength: FloatProperty(
        name="Smooth Strength", default=0.7, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description="Strength of each smoothing pass")
    surface_smooth_preserve_splashes: FloatProperty(
        name="Preserve Splashes", default=0.0, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description=("Smooth less where liquid is thin, to keep splashes"))
    surface_detail_enabled: BoolProperty(
        name="Sharp Surfacing", default=False,
        update=_request_surface_refresh,
        description=("Sharper mesh: flatter calm water, thin sheets, crisp edges"))
    surface_detail_neighbor_radius: FloatProperty(
        name="Neighbour Radius", default=2.0, min=1.0, max=4.0,
        update=_request_surface_refresh,
        description=("How far each particle looks to shape itself, in cells"))
    surface_detail_max_stretch: FloatProperty(
        name="Max Stretch", default=4.0, min=1.0, max=8.0,
        update=_request_surface_refresh,
        description=("How thin sheets may get. Higher is sharper but can streak"))
    surface_detail_flatten: FloatProperty(
        name="Flatten", default=0.5, min=0.0, max=1.0,
        update=_request_surface_refresh,
        description=("Flatten bumpy calm water"))
    surface_waves_enabled: BoolProperty(
        name="Surface Waves", default=False,
        update=_request_surface_refresh,
        description=("Add fine ripples the grid is too coarse to show"))
    surface_waves_detail: FloatProperty(
        name="Wave Detail", default=0.5, min=0.1, max=1.0,
        update=_request_surface_refresh,
        description=("Ripple spacing. Lower is finer and costs more"))
    surface_waves_strength: FloatProperty(
        name="Wave Strength", default=1.0, min=0.0, max=10.0,
        update=_request_surface_refresh,
        description=("How choppy the ripples are"))
    surface_waves_damping: FloatProperty(
        name="Wave Damping", default=1.5, min=0.0, max=20.0,
        update=_request_surface_refresh,
        description=("How fast ripples fade"))
    surface_sheet_detail_enabled: BoolProperty(
        name="Sheet Detail", default=False,
        update=_request_surface_refresh,
        description=("Let thin sheets tear into lace and drops (experimental)"))
    surface_sheet_detail_split: IntProperty(
        name="Split", default=8, min=2, max=27,
        update=_request_surface_refresh,
        description=("Small particles made from each sheet particle"))
    surface_sheet_detail_thin: FloatProperty(
        name="Thin Below", default=0.35, min=0.05, max=0.9,
        update=_request_surface_refresh,
        description=("How thin liquid must be to count as a sheet"))
    surface_sheet_detail_max_age: FloatProperty(
        name="Max Age", default=2.0, min=0.1, max=10.0,
        update=_request_surface_refresh,
        description=("Lifetime of the small particles, in seconds"))

    # Whitewater
    whitewater_enabled: BoolProperty(
        name="Whitewater", default=False,
        update=_request_whitewater_refresh,
        description="Add foam, spray and bubbles")
    max_whitewater: IntProperty(
        name="Max Whitewater", default=1_000_000, min=1024, max=20_000_000,
        update=_request_rebuild,
        description="Most whitewater particles")
    ww_churn_decay: FloatProperty(
        name="Churn Decay", default=2.0, min=0.0, update=_request_live,
        description="How fast churn fades after motion calms")
    ww_churn_gain: FloatProperty(
        name="Churn Gain", default=1.0, min=0.0, update=_request_live,
        description="How much rough motion builds churn")
    ww_churn_threshold: FloatProperty(
        name="Churn Threshold", default=0.5, min=0.0, update=_request_live,
        description="Churn needed before whitewater appears. Higher means less")
    ww_emission_rate: FloatProperty(
        name="Emission Rate", default=2.0, min=0.0, update=_request_live,
        description="How much whitewater is made")
    ww_surface_band: FloatProperty(
        name="Surface Band", default=2.0, min=0.05, soft_max=8.0,
        update=_request_live,
        description="How far from the surface whitewater can start, in cells")
    ww_min_speed: FloatProperty(
        name="Min Speed", default=0.5, min=0.0, update=_request_live,
        description="Slowest liquid that makes whitewater")
    ww_life_min: FloatProperty(
        name="Life Min", default=1.0, min=0.0, update=_request_live,
        description="Shortest whitewater lifetime, in seconds")
    ww_life_max: FloatProperty(
        name="Life Max", default=3.0, min=0.0, update=_request_live,
        description="Longest whitewater lifetime, in seconds")
    ww_foam_band: FloatProperty(
        name="Foam Band", default=1.0, min=0.05, soft_max=8.0,
        update=_request_live,
        description="Depth that counts as foam. Deeper is bubbles, above is spray")
    ww_spray_min_speed: FloatProperty(
        name="Spray Speed", default=0.5, min=0.0, update=_request_live,
        description="Set the minimum speed required to enter spray above the foam band")
    ww_type_hysteresis: FloatProperty(
        name="Type Hysteresis", default=0.25, min=0.0, max=0.95,
        update=_request_live,
        description="Separate foam/bubble/spray enter and exit thresholds to prevent rapid type flicker")
    ww_foam_advection: FloatProperty(
        name="Foam Follows Flow", default=1.0, min=0.0, max=1.0,
        update=_request_live,
        description="How closely foam follows the liquid. 1 follows fully")
    ww_foam_preservation: FloatProperty(
        name="Foam Preservation", default=0.0, min=0.0, max=1.0,
        update=_request_live,
        description="Slow foam aging in dense whitewater regions when density influence is enabled")
    ww_foam_density_influence: FloatProperty(
        name="Foam Density Influence", default=0.0, min=0.0, soft_max=1.0,
        update=_request_live,
        description="Scale how strongly local whitewater density contributes to foam preservation")
    ww_foam_life_multiplier: FloatProperty(
        name="Foam Life", default=1.0, min=0.01, soft_max=5.0,
        update=_request_live,
        description="Multiply base lifetime while particles are classified as foam")
    ww_bubble_drag: FloatProperty(
        name="Bubble Drag", default=4.0, min=0.0, update=_request_live,
        description="How closely bubbles follow the liquid")
    ww_bubble_buoyancy: FloatProperty(
        name="Bubble Buoyancy", default=1.0, min=0.0, soft_max=4.0,
        update=_request_live,
        description="Scale acceleration opposite gravity for particles classified as bubbles")
    ww_bubble_life_multiplier: FloatProperty(
        name="Bubble Life", default=1.0, min=0.01, soft_max=5.0,
        update=_request_live,
        description="Multiply base lifetime while particles are classified as bubbles")
    ww_spray_drag: FloatProperty(
        name="Spray Drag", default=0.2, min=0.0, update=_request_live,
        description="Air drag on spray")
    ww_spray_gravity_scale: FloatProperty(
        name="Spray Gravity", default=1.0, min=0.0, soft_max=4.0,
        update=_request_live,
        description="Scale scene gravity for particles classified as spray")
    ww_spray_life_multiplier: FloatProperty(
        name="Spray Life", default=1.0, min=0.01, soft_max=5.0,
        update=_request_live,
        description="Multiply base lifetime while particles are classified as spray")

    # Height source
    height_enabled: BoolProperty(
        name="Height Fill", default=False,
        update=_request_reset,
        description="Fill the domain with liquid up to a height")
    height_base: FloatProperty(
        name="Base Height", default=0.3, subtype="DISTANCE",
        update=_request_reset,
        description="Fill level (world Z)")
    height_back_mode: EnumProperty(
        name="Back Mode", items=HEIGHT_BACK_MODE_ITEMS, default="FLAT",
        update=_request_reset,
        description="Flat back, or shaped by the Height Profile image")
    height_profile_image: PointerProperty(
        name="Height Profile", type=bpy.types.Image, update=_request_reset,
        description="Greyscale image that shapes the fill height")
    height_profile_scale: FloatProperty(
        name="Profile Scale", default=1.0, update=_request_reset,
        description="How tall the image shapes the fill")
    height_emission_mode: EnumProperty(
        name="Fill Lifecycle", items=_items(SourceEmissionMode),
        default=SourceEmissionMode.INITIAL_FILL.name,
        update=_request_reset,
        description="Fill once, or keep it topped up")
    height_error: StringProperty(
        name="Height Fill Error", default="",
        description="Most recent error reported while filling the height source, if any")
    height_velocity: FloatVectorProperty(
        name="Velocity", size=3, default=(0.0, 0.0, 0.0), subtype="VELOCITY",
        update=_request_reset,
        description="Starting speed of the fill liquid")
    height_emit_particles: BoolProperty(
        name="Emit Particles", default=True, update=_request_reset,
        description="Add particles in the fill region")

    # Production render attributes
    # Inventory changes are reset-tier because color/source/UID channels are
    # allocated only when selected and cache signatures include every toggle.
    # The master switch gates the whole inventory; off skips the per-frame
    # attribute readback, transfer, publication and cache bytes.
    export_attributes: BoolProperty(
        name="Export Attributes", default=False, update=_request_reset,
        description=(
            "Save extra point data (velocity, age, motion blur). Slower"))
    surface_attribute_velocity: BoolProperty(
        name="Velocity", default=True, update=_request_reset,
        description="Publish world-units-per-second liquid velocity on surface vertices")
    surface_attribute_speed: BoolProperty(
        name="Speed", default=False, update=_request_reset,
        description="Publish scalar liquid speed on surface vertices")
    surface_attribute_vorticity: BoolProperty(
        name="Vorticity", default=False, update=_request_reset,
        description="Sample projected-grid curl onto surface vertices")
    surface_attribute_age: BoolProperty(
        name="Age", default=False, update=_request_reset,
        description="Transfer nearest liquid-particle age to surface vertices")
    surface_attribute_lifetime: BoolProperty(
        name="Lifetime", default=False, update=_request_reset,
        description="Transfer nearest liquid-particle lifetime to surface vertices")
    surface_attribute_color: BoolProperty(
        name="Color", default=False, update=_request_reset,
        description="Allocate source color and transfer it to surface vertices")
    surface_attribute_source_id: BoolProperty(
        name="Source ID", default=False, update=_request_reset,
        description="Allocate deterministic source identity and transfer it to the surface")
    surface_attribute_viscosity: BoolProperty(
        name="Viscosity", default=False, update=_request_reset,
        description="Transfer liquid-particle viscosity to surface vertices")
    surface_attribute_density: BoolProperty(
        name="Density", default=False, update=_request_reset,
        description="Transfer liquid-particle density to surface vertices")
    surface_attribute_motion: BoolProperty(
        name="Motion Blur", default=True, update=_request_reset,
        description="Publish Blender's conventional per-frame velocity attribute")
    particles_attribute_velocity: BoolProperty(
        name="Velocity", default=False, update=_request_reset,
        description="Publish liquid-particle velocity")
    particles_attribute_speed: BoolProperty(
        name="Speed", default=False, update=_request_reset,
        description="Publish liquid-particle speed")
    particles_attribute_vorticity: BoolProperty(
        name="Vorticity", default=False, update=_request_reset,
        description="Sample projected-grid curl at liquid particles")
    particles_attribute_age: BoolProperty(
        name="Age", default=True, update=_request_reset,
        description="Publish liquid-particle age")
    particles_attribute_lifetime: BoolProperty(
        name="Lifetime", default=True, update=_request_reset,
        description="Publish liquid-particle lifetime")
    particles_attribute_color: BoolProperty(
        name="Color", default=False, update=_request_reset,
        description="Allocate and publish source color per liquid particle")
    particles_attribute_source_id: BoolProperty(
        name="Source ID", default=False, update=_request_reset,
        description="Allocate and publish deterministic source identity")
    particles_attribute_uid: BoolProperty(
        name="UID", default=False, update=_request_reset,
        description="Allocate and publish a monotonic deterministic particle identifier")
    particles_attribute_viscosity: BoolProperty(
        name="Viscosity", default=False, update=_request_reset,
        description="Publish liquid-particle viscosity")
    particles_attribute_density: BoolProperty(
        name="Density", default=False, update=_request_reset,
        description="Publish liquid-particle density")
    whitewater_attribute_velocity: BoolProperty(
        name="Velocity", default=False, update=_request_reset,
        description="Publish whitewater velocity")
    whitewater_attribute_speed: BoolProperty(
        name="Speed", default=False, update=_request_reset,
        description="Publish whitewater speed")
    whitewater_attribute_age: BoolProperty(
        name="Age", default=True, update=_request_reset,
        description="Publish whitewater age")
    whitewater_attribute_lifetime: BoolProperty(
        name="Lifetime", default=True, update=_request_reset,
        description="Publish whitewater lifetime")
    whitewater_attribute_type: BoolProperty(
        name="Type", default=True, options={"HIDDEN"},
        description="Persistent foam, bubble, and spray type; always published")

    # Diagnostics
    profiling_enabled: BoolProperty(
        name="Enable Profiling", default=False, update=_request_rebuild,
        description="Time each solver step")
    profiling_sync: BoolProperty(
        name="Accurate GPU Timing", default=True,
        update=_request_rebuild,
        description="Exact GPU timings, at some extra cost")


CLASSES = (
    FLUIDSIM_PG_object,
    FLUIDSIM_PG_scene,
    FLUIDSIM_PG_domain,
)


def register():
    from .unregister_guard import class_registration

    bindings = (
        (bpy.types.Scene, "fluidsim", FLUIDSIM_PG_scene),
        (bpy.types.Object, "fluidsim", FLUIDSIM_PG_object),
        (bpy.types.Object, "fluidsim_domain", FLUIDSIM_PG_domain),
    )
    # Do not overwrite properties owned by an earlier registration.
    for owner, name, _kind in bindings:
        if hasattr(owner, name):
            raise RuntimeError(f"FluidSim property already registered: {owner.__name__}.{name}")
    added = []
    with class_registration(CLASSES):
        try:
            for owner, name, kind in bindings:
                setattr(owner, name, PointerProperty(type=kind))
                added.append((owner, name))
        except Exception as exc:
            for owner, name in reversed(added):
                try:
                    delattr(owner, name)
                except Exception as undo_exc:
                    exc.add_note(f"FluidSim property rollback {name}: {undo_exc!r}")
                    print(f"FluidSim: could not roll back property {name}: {undo_exc!r}")
            raise


def unregister():
    from .unregister_guard import unregister_classes

    if hasattr(bpy.types.Object, "fluidsim_domain"):
        del bpy.types.Object.fluidsim_domain
    if hasattr(bpy.types.Object, "fluidsim"):
        del bpy.types.Object.fluidsim
    if hasattr(bpy.types.Scene, "fluidsim"):
        del bpy.types.Scene.fluidsim
    unregister_classes(CLASSES)
