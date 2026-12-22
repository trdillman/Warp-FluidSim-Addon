"""Staged workflow shelves for the 3D View sidebar: Setup, Simulate, Look, Bake.

The status/transport strip (``FLUIDSIM_PT_viewport_status``) stays pinned at the
top of the FluidSim tab with Play/Pause and Apply Changes. Below it, one
top-level panel per stage holds the handful of controls an artist reaches for at
that point in the work, so the common loop happens beside the viewport instead of
in the Scene Properties tree. Everything else stays one click away through the
existing Scene Properties panels; nothing is duplicated into a deep sidebar tree.

Every control is bound to the group that declares it
(:func:`~.pending_settings.declaring_group`), so an edit made here is the value the
solver reads.

The Bake stage is the only home of Cache & Production Bake: the Scene tab no
longer carries those panels. It draws the shared cache functions from
``ui_scene`` (the bake start / resume / restart / cancel state machine), plus
Storage & Range and Manage Cache shelves, so every cache control stays reachable.
"""

from __future__ import annotations

from pathlib import Path

import bpy

from . import file_compat
from ..sim import narrow_band
from .pending_settings import declaring_group
from .scene_access import active_domain_settings
from .ui_common import (
    FluidSimView3DPanel,
    active_object_role,
    draw_property,
    draw_readout_grid,
)
from .ui_scene import (
    cache_manage_available,
    draw_cache_bake,
    draw_cache_manage,
    draw_cache_playback,
    draw_resolution_readout,
)
from .ui_object import draw_collider_settings, height_fill_active

# Stage controls, kept as data so the Blender validator can pin them without
# re-deriving them from draw code.
SETUP_DOMAIN_PROPS = ("resolution_divisions", "particles_per_voxel")
SIMULATE_PROPS = (
    "sample_type",
    "flip_ratio",
    "viscosity_enabled",
    "viscosity_constant",
    "surface_tension_enabled",
    "surface_tension_coefficient",
    "use_scene_gravity",
    "gravity",
)
SIMULATE_READOUTS = (
    ("stat_step_ms", "Step (ms)"),
    ("stat_substeps", "Substeps"),
    ("stat_particles", "Particles"),
    ("stat_voxels", "Voxels"),
    ("stat_liquid_voxels", "Liquid voxels"),
    ("stat_cfl_clamped", "CFL clamped"),
)
# Only narrow-band mode counts liquid voxels; elsewhere the readout stays at 0.
NARROW_BAND_READOUTS = frozenset({"stat_liquid_voxels"})
# Hidden 4.0 learned pressure guess: "on" or "off (reason)", shown only while
# the (hidden) setting is on, so a silent fallback is still visible.
LEARNED_GUESS_READOUT = ("stat_learned_guess_message", "Learned guess")


def simulate_readouts(domain) -> tuple[tuple[str, str], ...]:
    """The Live Readout rows for ``domain``; optional rows only when their mode is on."""
    if getattr(domain, "narrow_band_enabled", False):
        rows = SIMULATE_READOUTS
    else:
        rows = tuple(pair for pair in SIMULATE_READOUTS
                     if pair[0] not in NARROW_BAND_READOUTS)
    if getattr(domain, "pressure_learned_guess", False):
        rows = rows + (LEARNED_GUESS_READOUT,)
    return rows


LOOK_PROPS = (
    "surface_enabled",
    "view_surface",
    "show_surface",
    "surface_smooth_iterations",
    "view_particles",
    "show_particles",
    "particle_display_fraction",
    "particle_display_scale",
    "whitewater_enabled",
    "ww_emission_rate",
    "show_whitewater",
    "show_overlay",
    "liquid_display_mode",
    "liquid_preview_scale",
    "liquid_preview_radius_multiplier",
    "liquid_preview_absorption",
)
LOOK_MATERIAL_PROPS = ("surface_material", "particle_material", "whitewater_material")
BAKE_PROPS = ("cache_path", "export_attributes")
# Drawn by the shared Production Bake draw; pinned so a rename there is caught.
BAKE_DELEGATED_PROPS = ("bake_start", "bake_end")
BAKE_STORAGE_PROPS = (
    "cache_compress",
    "checkpoint_interval",
    "cache_use_custom_range",
    "cache_frame_start",
    "cache_frame_end",
)
_SURFACE_VIEW_MODES = frozenset({"SURFACE", "SURFACE_PARTICLES"})
_PARTICLE_VIEW_MODES = frozenset({"PARTICLES", "SURFACE_PARTICLES"})


def _playback_only() -> bool:
    """True when Warp/CUDA cannot run, read through the probe the bake draws use."""
    from . import ui_scene

    probe = ui_scene._runtime_ui_state()[0]
    return probe is not None and not probe.available


class FluidSimStagePanel(FluidSimView3DPanel):
    """Base for the stage panels: any scene with FluidSim settings."""

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        return scene is not None and getattr(scene, "fluidsim", None) is not None


def _layout(panel):
    layout = panel.layout
    layout.use_property_split = True
    layout.use_property_decorate = False
    return layout


def _prop(layout, scene, name, **kwargs):
    """Draw ``name`` on the group that declares it; skip it when there is no group."""
    return draw_property(layout, declaring_group(scene, name), name, **kwargs)


def _is_advanced(scene) -> bool:
    """Fail-open Basic/Advanced gate matching the Scene Properties panels."""
    fs = getattr(scene, "fluidsim", None)
    return bool(fs is None or fs.ui_mode == "ADVANCED")


def draw_quality(layout, scene):
    """The Quality tier, drawn on the group that owns it, with what it means here.

    Under the dropdown: a note when the tier's values were edited by hand (with
    a one-click way back), or, on a file saved before 4.2, that the tier still
    works as the old hidden multiplier until it is chosen again.
    """
    from . import quality_tiers

    row = _prop(layout, scene, "quality")
    fs = getattr(scene, "fluidsim", None)
    tier = str(getattr(fs, "quality", "CUSTOM"))
    if tier == "CUSTOM" or active_domain_settings(scene) is None:
        return row
    if not quality_tiers.is_explicit(scene):
        if tier != "PREVIEW":
            note = layout.row()
            note.active = False
            note.label(text="Older file: pick the tier again to update", icon="INFO")
        return row
    summary = quality_tiers.tier_summary(scene)
    if summary:
        line = layout.row()
        line.active = False
        line.label(text=summary, icon="TIME")
    notice = quality_tiers.tier_notice(scene)
    if notice:
        layout.label(text=notice, icon="INFO")
    edited = quality_tiers.edited_settings(scene)
    if edited:
        box = layout.row(align=True)
        box.label(text="Edited by hand", icon="MODIFIER")
        box.operator("fluidsim.apply_quality_tier", text=f"Reset to {tier.title()}",
                     icon="LOOP_BACK")
    return row


def draw_liquid_preset(layout, scene):
    """Liquid dropdown and its Apply button, plus which liquid was applied last."""
    fs = scene.fluidsim
    row = layout.row(align=True)
    _prop(row, scene, "product_preset")
    apply = row.row(align=True)
    apply.enabled = fs.product_preset not in {"", "NONE"}
    apply.operator("fluidsim.apply_product_preset", text="Apply", icon="CHECKMARK")


def draw_narrow_band(layout, scene, domain):
    """The Narrow-Band Particles toggle, greyed with its reasons when blocked.

    A toggle that is already on stays usable so a blocked setup can always be
    switched back off.
    """
    if not hasattr(domain, "narrow_band_enabled"):
        return
    reasons = narrow_band.scene_blocking_reasons(
        domain, getattr(scene, "objects", ()))
    enabled = bool(domain.narrow_band_enabled)
    column = layout.column(align=True)
    column.enabled = enabled or not reasons
    _prop(column, scene, "narrow_band_enabled")
    if enabled:
        _prop(column, scene, "narrow_band_voxels")
    for reason in reasons:
        layout.label(text=reason, icon="INFO")


def draw_guided_setup_buttons(layout, *, primary_scale: float = 1.3):
    row = layout.row(align=True)
    row.scale_y = primary_scale
    preview = row.operator("fluidsim.setup_scene", text="Set Up & Play…", icon="PLAY")
    preview.start_preview = True
    only = layout.operator("fluidsim.setup_scene", text="Set Up Only…", icon="MOD_FLUIDSIM")
    only.start_preview = False


class FLUIDSIM_STAGE_PT_setup(FluidSimStagePanel, bpy.types.Panel):
    """Stage 1: choose quality, size the domain, and run guided setup."""

    bl_label = "1 · Setup"
    bl_idname = "FLUIDSIM_STAGE_PT_setup"
    bl_order = 10

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        fs = scene.fluidsim
        file_compat.draw_pre_bridge_warning(layout, scene)

        domain = active_domain_settings(scene)
        if domain is None:
            # The one obvious first move for an empty scene.
            box = layout.box()
            box.label(text="Start here: no liquid domain yet", icon="INFO")
            draw_guided_setup_buttons(box)

        draw_quality(layout, scene)
        draw_liquid_preset(layout, scene)

        if domain is not None:
            layout.separator()
            draw_property(layout, fs, "domain_object")
            column = layout.column(align=True)
            for name in SETUP_DOMAIN_PROPS:
                _prop(column, scene, name)
            draw_resolution_readout(layout, scene)
            draw_narrow_band(layout, scene, domain)

        layout.separator()
        layout.prop(fs, "ui_mode", expand=True)


class FLUIDSIM_STAGE_PT_setup_advanced(FluidSimStagePanel, bpy.types.Panel):
    """Capacity and re-run controls, shown only in the Advanced interface."""

    bl_label = "More Domain Options"
    bl_idname = "FLUIDSIM_STAGE_PT_setup_advanced"
    bl_parent_id = "FLUIDSIM_STAGE_PT_setup"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return FluidSimStagePanel.poll(context) and _is_advanced(context.scene)

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        if active_domain_settings(scene) is not None:
            column = layout.column(align=True)
            for name in (
                "max_particles",
                "auto_grow_particles",
                "topology_expand",
                "open_boundaries",
            ):
                _prop(column, scene, name)
            layout.separator()
            draw_guided_setup_buttons(layout, primary_scale=1.0)
        layout.operator(
            "fluidsim.open_scene_properties",
            text="All Domain Settings…",
            icon="PROPERTIES",
        )


class FLUIDSIM_STAGE_PT_setup_collider(FluidSimStagePanel, bpy.types.Panel):
    """The active collider's surface and rigid-body controls, beside the viewport."""

    bl_label = "Active Collider"
    bl_idname = "FLUIDSIM_STAGE_PT_setup_collider"
    bl_parent_id = "FLUIDSIM_STAGE_PT_setup"

    @classmethod
    def poll(cls, context):
        return (FluidSimStagePanel.poll(context)
                and getattr(getattr(context, "object", None), "fluidsim", None) is not None
                and active_object_role(context) == "COLLIDER")

    def draw_header(self, context):
        self.layout.label(text="", icon="MOD_PHYSICS")

    def draw(self, context):
        layout = _layout(self)
        obj = context.object
        layout.label(text=obj.name, icon="OBJECT_DATA")
        draw_collider_settings(
            layout, obj.fluidsim, columns=1,
            height_fill_enabled=height_fill_active(context))


def draw_simulate_controls(layout, scene, domain):
    """The physics an artist tunes while watching the preview.

    One drawing shared by the Simulate stage and the viewport-header popover, so
    both surfaces bind the same properties to the same owner.
    """
    transfer = layout.column(align=True)
    _prop(transfer, scene, "sample_type")
    if domain.sample_type == "FLIP":
        _prop(transfer, scene, "flip_ratio")

    viscosity = layout.column(align=True)
    _prop(viscosity, scene, "viscosity_enabled")
    if domain.viscosity_enabled and not domain.viscosity_from_particles:
        _prop(viscosity, scene, "viscosity_constant")

    tension = layout.column(align=True)
    _prop(tension, scene, "surface_tension_enabled")
    if domain.surface_tension_enabled:
        _prop(tension, scene, "surface_tension_coefficient")

    gravity = layout.column(align=True)
    _prop(gravity, scene, "use_scene_gravity")
    if not domain.use_scene_gravity:
        _prop(gravity, scene, "gravity")


class FLUIDSIM_STAGE_PT_simulate(FluidSimStagePanel, bpy.types.Panel):
    """Stage 2: the physics an artist tunes while watching the preview."""

    bl_label = "2 · Simulate"
    bl_idname = "FLUIDSIM_STAGE_PT_simulate"
    bl_order = 20

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        domain = active_domain_settings(scene)
        if domain is None:
            layout.label(text="Set up a liquid domain first.", icon="INFO")
            return

        body = layout
        if _playback_only():
            # The status panel above already says why; one short line here.
            note = layout.row()
            note.active = False
            note.label(text="Simulating needs an NVIDIA GPU", icon="INFO")
            body = layout.column()
            body.enabled = False

        draw_simulate_controls(body, scene, domain)

        body.separator()
        draw_readout_grid(
            body, scene.fluidsim, simulate_readouts(domain), title="Live Readout"
        )
        body.operator(
            "fluidsim.open_scene_properties",
            text="All Simulation Settings…",
            icon="PROPERTIES",
        )


def _draw_output_icons(row, scene, view_name, render_name):
    """The eye (3D view) and camera (render) toggles that sit beside an output."""
    group = declaring_group(scene, view_name)
    shown = bool(getattr(group, view_name, False))
    _prop(row, scene, view_name, text="", icon="HIDE_OFF" if shown else "HIDE_ON")
    group = declaring_group(scene, render_name)
    rendered = bool(getattr(group, render_name, False))
    _prop(row, scene, render_name, text="",
          icon="RESTRICT_RENDER_OFF" if rendered else "RESTRICT_RENDER_ON")


class FLUIDSIM_STAGE_PT_look(FluidSimStagePanel, bpy.types.Panel):
    """Stage 3: what the viewport shows, and which surfaces the solver builds."""

    bl_label = "3 · Look"
    bl_idname = "FLUIDSIM_STAGE_PT_look"
    bl_order = 30

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        fs = scene.fluidsim
        domain = active_domain_settings(scene)
        if domain is None:
            layout.label(text="Set up a liquid domain first.", icon="INFO")
            return

        # Outputs: one row per thing the solver can build. The checkbox builds
        # it, the eye shows it in the 3D view and the camera includes it in
        # the render.
        outputs = layout.column(align=True)
        outputs.label(text="Outputs")
        surface = outputs.column(align=True)
        row = surface.row(align=True)
        _prop(row, scene, "surface_enabled")
        _draw_output_icons(row, scene, "view_surface", "show_surface")
        if domain.surface_enabled:
            _prop(surface, scene, "surface_smooth_iterations", text="Smoothing")

        particles = outputs.column(align=True)
        row = particles.row(align=True)
        row.label(text="Particles")
        _draw_output_icons(row, scene, "view_particles", "show_particles")
        if fs.show_particles or fs.view_particles:
            _prop(particles, scene, "particle_display_fraction")
            _prop(particles, scene, "particle_display_scale")

        whitewater = outputs.column(align=True)
        # One Whitewater row: the checkbox simulates it and the eye beside it
        # shows or hides it (3D view and render together), so simulating but
        # hiding is still possible.
        row = whitewater.row(align=True)
        _prop(row, scene, "whitewater_enabled")
        if domain.whitewater_enabled:
            _prop(row, scene, "show_whitewater", text="",
                  icon="HIDE_OFF" if fs.show_whitewater else "HIDE_ON")
            _prop(whitewater, scene, "ww_emission_rate", text="Amount")

        _prop(layout, scene, "show_overlay", text="Viewport HUD")

        viewport = layout.column(align=True)
        _prop(viewport, scene, "liquid_display_mode")
        if fs.liquid_preview_enabled:
            _prop(viewport, scene, "liquid_preview_scale", text="Resolution")
            _prop(viewport, scene, "liquid_preview_radius_multiplier",
                  text="Radius")
            _prop(viewport, scene, "liquid_preview_absorption")


class FLUIDSIM_STAGE_PT_look_materials(FluidSimStagePanel, bpy.types.Panel):
    """Material pickers for the outputs the current view actually produces."""

    bl_label = "Materials"
    bl_idname = "FLUIDSIM_STAGE_PT_look_materials"
    bl_parent_id = "FLUIDSIM_STAGE_PT_look"
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return (
            FluidSimStagePanel.poll(context)
            and active_domain_settings(context.scene) is not None
        )

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        fs = scene.fluidsim
        domain = active_domain_settings(scene)
        # An output shown by its eye is styled even when it is not rendered.
        if fs.liquid_view_mode in _SURFACE_VIEW_MODES or fs.view_surface:
            _prop(layout, scene, "surface_material")
        if fs.liquid_view_mode in _PARTICLE_VIEW_MODES or fs.view_particles:
            _prop(layout, scene, "particle_material")
        if domain is not None and domain.whitewater_enabled:
            _prop(layout, scene, "whitewater_material")
        layout.operator(
            "fluidsim.open_scene_properties",
            text="All Output Settings…",
            icon="PROPERTIES",
        )


# Which cache directory each scene's re-bake offer belongs to.
_OFFER_CACHE: dict = {}


def _resolved(path) -> str:
    """One spelling of a cache directory, however the bake or the panel got it."""
    try:
        return str(Path(path).resolve())
    except (OSError, RuntimeError):
        return str(path)


def draw_cache_refusal(layout, context) -> None:
    """Say why the cache on disk cannot be played or resumed, and what to do.

    Two cases: a cache baked by FluidSim 2.x (its format is not read by 3.0), and
    a Resume that was refused because a source or collider animation no longer
    matches the frames already baked, which offers "Re-bake from frame N" with N
    the first frame that differs.
    """
    from ..io.cache import LEGACY_2X_CACHE_MESSAGE
    from . import ui_scene
    from .cache_bake import clear_rebake_offer, rebake_offer, rebake_offer_cache, scene_identity
    from .production_bake import bake_is_active
    from .ui_cache_state import cache_format_for_ui

    scene = context.scene
    if bake_is_active(scene):
        return
    directory = ui_scene._cache_directory(scene)
    if directory is not None and cache_format_for_ui(directory) == 2:
        ui_scene._draw_wrapped(layout, LEGACY_2X_CACHE_MESSAGE, icon="ERROR")
        return
    frame = rebake_offer(scene)
    if frame is not None and (
            directory is None
            or not (Path(directory) / "fluidsim_cache.json").is_file()):
        # The offer outlived its cache (freed, moved or re-pointed): drop it.
        clear_rebake_offer(scene)
        frame = None
    identity = scene_identity(scene)
    recorded = rebake_offer_cache(scene)
    if frame is None:
        _OFFER_CACHE.pop(identity, None)
    else:
        # The cache the refusal was recorded for, as stored by cache_bake; an
        # offer without one falls back to the first cache the panel saw it on.
        owner = _resolved(recorded) if recorded is not None else _OFFER_CACHE.setdefault(
            identity, _resolved(directory))
        if owner != _resolved(directory):
            # The scene has since been pointed at another cache, so the offer
            # does not apply here.
            clear_rebake_offer(scene)
            _OFFER_CACHE.pop(identity, None)
            frame = None
    if frame is not None:
        ui_scene._draw_wrapped(
            layout,
            f"A source or collider animation changed from frame {frame}. "
            "Frames before it still match.",
            icon="ERROR",
        )
        operator = layout.operator(
            "fluidsim.bake_resume",
            text=f"Re-bake from Frame {frame}…",
            icon="FILE_REFRESH",
        )
        operator.rebake = True
        operator.rebake_frame = frame


class FLUIDSIM_STAGE_PT_bake(FluidSimStagePanel, bpy.types.Panel):
    """Stage 4: bake the cache, play it back, and export from it."""

    bl_label = "4 · Bake & Export"
    bl_idname = "FLUIDSIM_STAGE_PT_bake"
    bl_order = 40

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        # The cache location is scene-level, so it stays editable (and an existing
        # cache stays manageable below) even before a domain exists.
        _prop(layout, scene, "cache_path")
        if active_domain_settings(scene) is None:
            layout.label(text="Set up a liquid domain first to bake.", icon="INFO")
            return
        file_compat.draw_kept_jacobi_notice(layout, active_domain_settings(scene))

        if _playback_only():
            # No solver here: load a cache, play it, export from it. Baking and
            # solver-driven export need CUDA, so they are not offered.
            layout.separator()
            note = layout.row()
            note.active = False
            note.label(text="Baking needs an NVIDIA GPU", icon="INFO")
            draw_cache_refusal(layout, context)
            draw_cache_playback(layout, context)
            layout.separator()
            layout.operator(
                "fluidsim.export_alembic",
                text="Export Surface as Alembic…", icon="EXPORT")
            layout.operator(
                "fluidsim.export_usd",
                text="Export Liquid as USD…", icon="EXPORT")
            layout.operator(
                "fluidsim.export_vdb",
                text="Export Liquid Level Set as VDB...", icon="EXPORT")
            return

        _prop(layout, scene, "export_attributes")

        # One shared drawing of the bake state machine (start / resume / restart /
        # cancel, progress, runtime readiness).
        layout.separator()
        draw_cache_refusal(layout, context)
        draw_cache_playback(layout, context)
        layout.separator()
        draw_cache_bake(layout, context)

        layout.separator()
        export = layout.column(align=True)
        export.operator(
            "fluidsim.export_frame", text="Export Current Frame…", icon="EXPORT"
        )
        export.operator(
            "fluidsim.export_alembic",
            text="Export Surface as Alembic…", icon="EXPORT")
        export.operator(
            "fluidsim.export_usd",
            text="Export Liquid as USD…", icon="EXPORT")
        export.operator(
            "fluidsim.export_vdb",
            text="Export Liquid Level Set as VDB...", icon="EXPORT")


class FLUIDSIM_STAGE_PT_bake_storage(FluidSimStagePanel, bpy.types.Panel):
    """Cache compression, checkpoint spacing and the shared playback/export range."""

    bl_label = "Storage & Range"
    bl_idname = "FLUIDSIM_STAGE_PT_bake_storage"
    bl_parent_id = "FLUIDSIM_STAGE_PT_bake"
    bl_order = 1
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = _layout(self)
        scene = context.scene
        fs = scene.fluidsim
        _prop(layout, scene, "cache_compress")
        _prop(layout, scene, "checkpoint_interval")
        _prop(layout, scene, "cache_use_custom_range")
        if fs.cache_use_custom_range:
            row = layout.row(align=True)
            _prop(row, scene, "cache_frame_start")
            _prop(row, scene, "cache_frame_end")


class FLUIDSIM_STAGE_PT_bake_manage(FluidSimStagePanel, bpy.types.Panel):
    """Integrity scan, move, rename and free, for a recognized FluidSim cache."""

    bl_label = "Manage Cache"
    bl_idname = "FLUIDSIM_STAGE_PT_bake_manage"
    bl_parent_id = "FLUIDSIM_STAGE_PT_bake"
    bl_order = 2
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return FluidSimStagePanel.poll(context) and cache_manage_available(context)

    def draw(self, context):
        draw_cache_manage(_layout(self), context)


STAGE_PANEL_CLASSES = (
    FLUIDSIM_STAGE_PT_setup,
    FLUIDSIM_STAGE_PT_setup_collider,
    FLUIDSIM_STAGE_PT_setup_advanced,
    FLUIDSIM_STAGE_PT_simulate,
    FLUIDSIM_STAGE_PT_look,
    FLUIDSIM_STAGE_PT_look_materials,
    FLUIDSIM_STAGE_PT_bake,
    FLUIDSIM_STAGE_PT_bake_storage,
    FLUIDSIM_STAGE_PT_bake_manage,
)


def register():
    from ..unregister_guard import register_classes

    register_classes(STAGE_PANEL_CLASSES)


def unregister():
    from ..unregister_guard import unregister_classes

    unregister_classes(STAGE_PANEL_CLASSES)
