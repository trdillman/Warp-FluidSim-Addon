"""Capability-owned Blender operators."""

from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty

from . import common as _runtime

_FLUIDSIM_OT_session_base = _runtime._FLUIDSIM_OT_session_base


def _preset_field_owner(scene):
    """Resolve each preset field to the settings group that declares it.

    Most preset fields feed the solver and are declared on the active domain
    settings. Output and cache-bake fields (``whitewater_output_mode``,
    ``cache_compress``, ``checkpoint_interval``) are declared on
    ``scene.fluidsim``. Writing or reading those through the domain target
    raises. ``pending_settings.declaring_group()`` holds the partition.
    """
    from ..blender.pending_settings import declaring_group

    return lambda key: declaring_group(scene, key)


class FLUIDSIM_OT_apply_product_preset(bpy.types.Operator):
    """Apply a validated built-in or user product preset"""

    bl_idname = "fluidsim.apply_product_preset"
    bl_label = "Apply FluidSim Preset"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        # A preset can reset or reinitialize the shared solver session.
        return _runtime._bake_poll(cls, context)

    def execute(self, context):
        from ..presets import library
        from ..blender import pending_settings
        from ..blender.scene_access import active_domain_settings

        identifier = str(context.scene.fluidsim.product_preset or "")
        if identifier in {"", "NONE"}:
            self.report({"WARNING"}, "Choose a preset from the list first")
            return {"CANCELLED"}
        target = active_domain_settings(context.scene)
        if target is None:
            self.report({"ERROR"}, "Designate a FluidSim domain object before applying a preset")
            return {"CANCELLED"}
        from ..blender import quality_tiers

        before_recipe = quality_tiers.recipe_for(context.scene)
        try:
            preset = library.load_preset(identifier)
            if quality_tiers.is_explicit(context.scene) and before_recipe is not None:
                # Quality owns resolution and solver effort; a liquid saved
                # before 4.2 may still carry those keys, so they are dropped.
                preset = library.without_quality_settings(preset)
                if preset is None:
                    self.report({"INFO"}, "This liquid has no settings left to apply")
                    return {"CANCELLED"}
            # Write preset values to the active domain settings so the solver
            # (which builds from active_domain_settings) actually picks them up.
            result = library.apply_preset(
                context.scene, preset,
                target=target,
                field_target=_preset_field_owner(context.scene),
            )
        except Exception as exc:  # noqa: BLE001
            self.report({"ERROR"}, f"Preset could not be applied: {exc}")
            return {"CANCELLED"}
        # A liquid never changes resolution, but viscosity or surface tension
        # needs a higher substep cap: only that one tier value follows it.
        quality_tiers.follow_liquid_substeps(context.scene, before_recipe)
        message = result.message
        # A preset marked requires_reset only takes effect after the solver
        # picks up the new values. Route through the Pending Settings state
        # machine rather than forcing a plain reset: some preset fields (e.g.
        # voxel_size, leaf_capacity) are REINITIALIZE-tier and need a full
        # rebuild, and only apply_pending_reinitialize()/apply_pending_reset()
        # complete the matching applied-state transition. A plain reset always
        # captures with reset_only=True, leaving the applied reinit signature
        # stale so REINIT_PENDING immediately reappears after a preset that
        # touched a reinit-tier field (see AGENTS.md:L21).
        if result.requires_reset:
            sess = _runtime._bridge().session()
            owns_scene = getattr(sess, "owns_scene", lambda _scene: sess.active)
            if owns_scene(context.scene):
                try:
                    pending_settings.refresh_pending_state(context.scene, sess)
                    action = pending_settings.pending_presentation(context.scene)["action"]
                    if action == "REINIT_PENDING":
                        pending_settings.apply_pending_reinitialize(context.scene)
                        message = f"{result.message} — solver reinitialized"
                    elif action == "RESET_PENDING":
                        pending_settings.apply_pending_reset(context.scene)
                        message = f"{result.message} — solver reset"
                except Exception as exc:  # noqa: BLE001
                    context.scene.fluidsim.status = result.message
                    self.report(
                        {"ERROR"},
                        f"{result.message}, but the solver could not be updated: {exc}",
                    )
                    return {"CANCELLED"}
        context.scene.fluidsim.status = message
        self.report({"INFO"}, message)
        return {"FINISHED"}


class FLUIDSIM_OT_apply_quality_tier(bpy.types.Operator):
    """Set resolution and solver effort back to the Quality tier, sized to this domain"""

    bl_idname = "fluidsim.apply_quality_tier"
    bl_label = "Reset to Quality Tier"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        from ..blender.scene_access import active_domain_settings

        scene = getattr(context, "scene", None)
        fs = getattr(scene, "fluidsim", None)
        if fs is None or fs.quality == "CUSTOM":
            return False
        if active_domain_settings(scene) is None:
            cls.poll_message_set("Set up a liquid domain first")
            return False
        return _runtime._bake_poll(cls, context)

    def execute(self, context):
        from ..blender import quality_tiers

        changed = quality_tiers.apply_tier(context.scene)
        tier = context.scene.fluidsim.quality.title()
        self.report({"INFO"}, f"{tier}: {len(changed)} setting(s) reset" if changed
                    else f"Already matches {tier}")
        return {"FINISHED"}


class FLUIDSIM_OT_preconditioner_notice(bpy.types.Operator):
    """Answer the 4.0 notice on a file that kept the Jacobi preconditioner"""

    bl_idname = "fluidsim.preconditioner_notice"
    bl_label = "Pressure Preconditioner"
    bl_options = {"REGISTER", "UNDO"}

    action: EnumProperty(
        name="Action",
        items=[
            ("MULTIGRID", "Use Multigrid", "Switch this domain to the 4.0 default, which holds deep liquid at its true height"),
            ("KEEP", "Keep Jacobi", "Keep the Jacobi preconditioner this file was made with and hide the notice"),
        ],
        default="MULTIGRID",
        description="Choose whether this domain switches to Multigrid or keeps Jacobi",
    )

    @classmethod
    def poll(cls, context):
        from ..blender.scene_access import active_domain_settings

        return active_domain_settings(context.scene) is not None

    def execute(self, context):
        from ..blender import file_compat
        from ..blender.scene_access import active_domain_settings

        settings = active_domain_settings(context.scene)
        if settings is None:
            return {"CANCELLED"}
        if self.action == "MULTIGRID":
            # A normal assignment, so the live session picks it up.
            settings.pressure_preconditioner = "MULTIGRID"
        file_compat.clear_kept_jacobi_notice(settings)
        return {"FINISHED"}


class FLUIDSIM_OT_save_product_preset(bpy.types.Operator):
    """Capture allow-listed scene settings as an atomic user preset"""

    bl_idname = "fluidsim.save_product_preset"
    bl_label = "Save User Preset"
    bl_options = {"REGISTER"}

    preset_id: StringProperty(
        name="Identifier",
        default="my_water",
        description="Lowercase stable identifier using letters, numbers, and underscores",
    )
    preset_name: StringProperty(name="Name", default="My Water")
    description: StringProperty(name="Description", default="My own liquid")
    expected_scale: StringProperty(name="Expected Scale", default="Any scale; resolution comes from Quality")
    performance_cost: EnumProperty(
        name="Performance Cost",
        items=(("Low", "Low", ""), ("Medium", "Medium", ""),
               ("High", "High", ""), ("Very High", "Very High", "")),
        default="Medium",
    )
    overwrite: BoolProperty(name="Overwrite Existing", default=False)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=520)

    def execute(self, context):
        from ..presets import library
        from ..blender.scene_access import active_domain_settings

        source = active_domain_settings(context.scene)
        if source is None:
            self.report({"ERROR"}, "Designate a FluidSim domain object before saving a preset")
            return {"CANCELLED"}
        try:
            preset = library.capture_scene_preset(
                context.scene,
                identifier=self.preset_id,
                name=self.preset_name,
                description=self.description,
                expected_scale=self.expected_scale,
                performance_cost=self.performance_cost,
                # Snapshot the domain settings the solver uses.
                source=source,
                field_source=_preset_field_owner(context.scene),
            )
            path = library.save_user_preset(
                preset, overwrite=bool(self.overwrite)
            )
        except Exception as exc:  # noqa: BLE001
            self.report({"ERROR"}, f"User preset could not be saved: {exc}")
            return {"CANCELLED"}
        context.scene.fluidsim.status = f"Saved user preset: {path.name}"
        self.report({"INFO"}, context.scene.fluidsim.status)
        return {"FINISHED"}
