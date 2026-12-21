"""Demo Gallery for FluidSim canonical scenes in the 3D Viewport N-panel.

Provides discovery, inspection, and safe scene loading of the 10 canonical
simulations (Dam Break, Crown Splash, Paddle Stir, Chromatic Vortex, Density
Ladder, Water Wheel, Viscosity Race, Deep Plunge, Zero-G Droplet) plus the
Nets Showcase (Surface Nets mesh).
Loading always appends the demo into a New Scene, preserving active user
work and initial empty scenes.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import bpy

from . import surface_backend
from .scene_access import active_domain_settings
from .scene_bridge import release_session
from .ui_common import FluidSimView3DPanel

_types = getattr(bpy, "types", None)
_Operator = getattr(_types, "Operator", object) if _types else object
_Panel = getattr(_types, "Panel", object) if _types else object

_props = getattr(bpy, "props", None)
_StringProp = getattr(_props, "StringProperty", lambda **kw: None) if _props else (lambda **kw: None)

# Canonical demo catalog metadata matching DEMO_SCENE_CONTRACT.md and demos/MANIFEST.md
DEMO_CATALOG: dict[str, dict[str, Any]] = {
    "dam_break": {
        "title": "Dam Break",
        "scene_title": "Dam Break (Demo)",
        "blend_filename": "dam_break.blend",
        "preview_filename": "dam_break.png",
        "icon": "MOD_FLUIDSIM",
        "subtitle": "Flood over rocks",
        "description": "A wall of water floods a rocky cove, with spray and foam.",
        "tags": ("Whitewater", "Obstacles"),
        "key_feature": "Fast flow around obstacles, with whitewater.",
    },
    "crown_splash": {
        "title": "Crown Splash",
        "scene_title": "Crown Splash (Demo)",
        "blend_filename": "crown_splash.blend",
        "preview_filename": "crown_splash.png",
        "icon": "MATFLUID",
        "subtitle": "Drop into a pool",
        "description": "A drop hits a shallow pool and throws up a crown.",
        "tags": ("Splash", "Whitewater"),
        "key_feature": "Thin sheets and spray from a fast impact.",
    },
    "paddle_stir": {
        "title": "Paddle Stir",
        "scene_title": "Paddle Stir (Demo)",
        "blend_filename": "paddle_stir.blend",
        "preview_filename": "paddle_stir.png",
        "icon": "FORCE_VORTEX",
        "subtitle": "Moving paddle",
        "description": "A spinning paddle stirs water in a round tank.",
        "tags": ("Moving Collider", "Animation"),
        "key_feature": "Animated objects push the liquid.",
    },
    "chromatic_vortex": {
        "title": "Color Vortex",
        "scene_title": "Chromatic Vortex (Demo)",
        "blend_filename": "chromatic_vortex.blend",
        "preview_filename": "chromatic_vortex.png",
        "icon": "COLOR",
        "subtitle": "Colors mixing",
        "description": "Red and blue streams swirl and mix inside a glass.",
        "tags": ("Color Mixing", "Vortex Force"),
        "key_feature": "Liquid carries colour and blends it.",
    },
    "buoyancy_ladder": {
        "title": "Density Ladder",
        "scene_title": "Density Ladder (Demo)",
        "blend_filename": "buoyancy_ladder.blend",
        "preview_filename": "buoyancy_ladder.png",
        "icon": "SORTSIZE",
        "subtitle": "Float or sink",
        "description": "Four blocks of different weight drop in; light ones float, the heavy one sinks.",
        "tags": ("Rigid Bodies", "Buoyancy"),
        "key_feature": "Objects float at a depth set by their density.",
    },
    "water_wheel": {
        "title": "Water Wheel",
        "scene_title": "Water Wheel (Demo)",
        "blend_filename": "water_wheel.blend",
        "preview_filename": "water_wheel.png",
        "icon": "MOD_SCREW",
        "subtitle": "Stream turns it",
        "description": "A falling stream turns a paddle wheel on its axle.",
        "tags": ("Rigid Bodies", "Inflow + Drain"),
        "key_feature": "Liquid drives an object locked to one axis.",
    },
    "viscosity_race": {
        "title": "Viscosity Race",
        "scene_title": "Viscosity Race (Demo)",
        "blend_filename": "viscosity_race.blend",
        "preview_filename": "viscosity_race.png",
        "icon": "MOD_SMOOTH",
        "subtitle": "Thin vs thick",
        "description": "Water, syrup and tar collapse side by side; thicker liquid runs slower.",
        "tags": ("Viscosity", "Per-Source"),
        "key_feature": "Each source can have its own thickness.",
    },
    "deep_plunge": {
        "title": "Deep Plunge",
        "scene_title": "Deep Plunge (Demo)",
        "blend_filename": "deep_plunge.blend",
        "preview_filename": "deep_plunge.png",
        "icon": "PARTICLE_DATA",
        "subtitle": "Deep, fast tank",
        "description": "A block of water drops into a deep tank using far fewer particles.",
        "tags": ("Narrow Band", "Fast"),
        "key_feature": "Narrow Band keeps particles only near the surface.",
    },
    "capillary_droplet": {
        "title": "Zero-G Droplet",
        "scene_title": "Zero-G Droplet (Demo)",
        "blend_filename": "capillary_droplet.blend",
        "preview_filename": "capillary_droplet.png",
        "icon": "META_BALL",
        "subtitle": "Surface tension",
        "description": "With gravity off, surface tension pulls a bar of liquid into a ball.",
        "tags": ("Surface Tension", "Zero Gravity"),
        "key_feature": "Surface tension alone shapes the liquid.",
    },
    "nets_showcase": {
        "title": "Nets Showcase",
        "scene_title": "Nets Showcase (Demo)",
        "blend_filename": "nets_showcase.blend",
        "preview_filename": "nets_showcase.png",
        "icon": "MOD_OCEAN",
        "subtitle": "Sharp mesh",
        "description": "Three drops fall into a trough in slow motion, meshed with Surface Nets.",
        "tags": ("Surface Nets", "Slow Motion"),
        "key_feature": "Keeps thin sheets and small drops in the mesh.",
        # The mesh backend is read from the environment when the solver starts and
        # cannot be saved in a .blend, so loading this demo switches it on.
        "surface_backend": "nets",
    },
}

def _apply_demo_surface_backend(demo: dict[str, Any]) -> str | None:
    """Switch the render surface backend for ``demo``; return a warning if it cannot apply.

    The scene also carries the request (see ``surface_backend``), so it holds when the
    artist switches away and back.
    """
    wanted = demo.get("surface_backend")
    if wanted:
        if wanted == "nets":
            try:
                from ..sim import surface

                available = bool(surface.SURFACE_NETS_AVAILABLE)
            except Exception:  # noqa: BLE001 - a missing runtime is reported at Initialize
                available = True
            if not available:
                return (f"{demo['title']} needs the Surface Nets mesh, which this Warp does not "
                        "provide; it will use the default mesh")
    surface_backend.apply(wanted)
    return None

_preview_collection = None


def get_preview_collection():
    """Return the cached preview collection, or None if previews are unavailable."""
    global _preview_collection
    if _preview_collection is None:
        try:
            import bpy.utils.previews

            _preview_collection = bpy.utils.previews.new()
        except Exception:
            _preview_collection = None
    return _preview_collection


def cleanup_preview_icons():
    """Unload custom preview icon collection."""
    global _preview_collection
    if _preview_collection is not None:
        try:
            import bpy.utils.previews

            bpy.utils.previews.remove(_preview_collection)
        except Exception:
            pass
        _preview_collection = None


_ADDON_DIR = Path(__file__).resolve().parents[1]

# Gallery thumbnails ship inside the add-on (tracked in git), rendered from the
# live demos by ``tools/demos/render_gallery_thumbnails.py``.
DEMO_PREVIEW_DIR = _ADDON_DIR / "resources" / "demo_previews"

# Where demo files are looked for, in priority order.
DEMO_SEARCH_DIRS: tuple[Path, ...] = (
    _ADDON_DIR.parent / "demos",  # repository checkout (development workflow)
    _ADDON_DIR / "resources" / "demos",  # bundled with an installed extension
    _ADDON_DIR / "demos",  # add-on sibling folder
)


def _find_demo_asset(filename: str | None) -> Path | None:
    """Return the first existing ``filename`` across :data:`DEMO_SEARCH_DIRS`."""
    if not filename:
        return None
    for directory in DEMO_SEARCH_DIRS:
        path = directory / filename
        if path.is_file():
            return path
    return None


def resolve_demo_blend_path(demo_id: str) -> Path | None:
    """Resolve the filesystem path to the canonical .blend file for demo_id."""
    meta = DEMO_CATALOG.get(demo_id)
    return _find_demo_asset(meta["blend_filename"]) if meta else None


def resolve_demo_preview_path(demo_id: str) -> Path | None:
    """Resolve the path to a PNG preview thumbnail for demo_id, if present."""
    meta = DEMO_CATALOG.get(demo_id)
    filename = meta.get("preview_filename") if meta else None
    if not filename:
        return None
    shipped = DEMO_PREVIEW_DIR / filename
    if shipped.is_file():
        return shipped
    return _find_demo_asset(filename)


def demo_render_filepath(demo_id: str) -> str:
    """Blend-relative render output for an opened demo scene."""
    return f"//fluidsim_demo_renders/{demo_id}_"


def available_demo_ids() -> tuple[str, ...]:
    """Catalog ids whose .blend file exists on disk, in catalog order."""
    return tuple(d for d in DEMO_CATALOG if resolve_demo_blend_path(d) is not None)


# The sidebar polls the gallery on every redraw, which during playback is every frame;
# each check stats up to three paths per demo. Demo files do not come and go while
# a timeline plays, so the answer is reused for a moment.
_AVAILABILITY_TTL_S = 2.0
_availability_cache: dict[str, Any] = {"key": None, "at": 0.0, "value": False}


def _any_demo_available() -> bool:
    key = (available_demo_ids, DEMO_SEARCH_DIRS)
    now = time.monotonic()
    cache = _availability_cache
    if cache["key"] == key and now - cache["at"] < _AVAILABILITY_TTL_S:
        return cache["value"]
    value = bool(available_demo_ids())
    cache.update(key=key, at=now, value=value)
    return value


def demo_tooltip(demo_id: str) -> str:
    """Hover text for a demo tile: one plain line on what it shows, then what loading does."""
    meta = DEMO_CATALOG.get(demo_id)
    if not meta:
        return FLUIDSIM_OT_load_demo.bl_description
    return f"{meta['description']}\nOpens in a new scene. Your scene is kept."


def is_scene_empty(scene: bpy.types.Scene | None) -> bool:
    """Return True if `scene` is an unmodified empty or default startup scene.

    An empty scene has no active FluidSim domain, and either has 0 objects
    or only contains standard default startup objects (Cube, Light, Camera)
    without animation, custom modifiers, or FluidSim roles.
    """
    if scene is None:
        return True

    if active_domain_settings(scene) is not None:
        return False

    objects = list(getattr(scene, "objects", ()))
    if len(objects) == 0:
        return True

    default_names = {"Cube", "Light", "Camera"}
    if len(objects) <= 3 and all(obj.name in default_names for obj in objects):
        for obj in objects:
            if getattr(obj, "animation_data", None) and obj.animation_data.action:
                return False
            if getattr(obj, "modifiers", None) and len(obj.modifiers) > 0:
                return False
            fs = getattr(obj, "fluidsim", None)
            if fs is not None and getattr(fs, "role", "NONE") != "NONE":
                return False
            if any(str(k).startswith("fluidsim") for k in obj.keys()):
                return False
        return True

    return False


def _unique_scene_name(desired_name: str, existing_scene=None) -> str:
    """Return a unique scene name starting with desired_name."""
    scenes = bpy.data.scenes
    if desired_name not in scenes or scenes[desired_name] == existing_scene:
        return desired_name
    idx = 2
    while f"{desired_name} {idx}" in scenes:
        idx += 1
    return f"{desired_name} {idx}"


class FLUIDSIM_OT_load_demo(_Operator):
    """Load a canonical FluidSim demo scene into a New Scene."""

    bl_idname = "fluidsim.load_demo"
    bl_label = "Load Demo Scene"
    bl_description = "Open this demo in a new scene. Your scene is kept"
    bl_options = {"REGISTER", "UNDO"}

    demo_id: _StringProp(
        name="Demo ID",
        description="Identifier of the demo to load",
        default="dam_break",
    )

    @classmethod
    def description(cls, context, properties):
        return demo_tooltip(getattr(properties, "demo_id", ""))

    @classmethod
    def poll(cls, context):
        # Loading releases the shared solver session, which a running bake
        # is still stepping (owner decision D2).
        from . import production_bake

        if production_bake.any_bake_active():
            cls.poll_message_set("A Production Bake is running; load demos after it ends")
            return False
        return True

    def execute(self, context):
        demo = DEMO_CATALOG.get(self.demo_id)
        if not demo:
            self.report({"ERROR"}, f"Unknown demo '{self.demo_id}'")
            return {"CANCELLED"}

        blend_path = resolve_demo_blend_path(self.demo_id)
        if blend_path is None or not blend_path.is_file():
            self.report(
                {"ERROR"},
                f"Demo blend file '{demo['blend_filename']}' not found on disk",
            )
            return {"CANCELLED"}

        current_scene = getattr(context, "scene", None)
        was_empty = is_scene_empty(current_scene)

        # Release active GPU solver session on the old scene before switching
        if current_scene is not None:
            try:
                release_session(current_scene)
            except Exception:
                pass

        existing_scene_names = {s.name for s in bpy.data.scenes}

        # Append the scene and its dependencies as local datablocks
        try:
            with bpy.data.libraries.load(str(blend_path), link=False) as (
                data_from,
                data_to,
            ):
                data_to.scenes = data_from.scenes
        except Exception as exc:
            self.report({"ERROR"}, f"Failed to load demo library: {exc}")
            return {"CANCELLED"}

        # Find the newly imported scene
        imported_scene = None
        for scn in data_to.scenes:
            if scn is not None:
                imported_scene = scn
                break

        if imported_scene is None:
            new_scenes = [
                s for s in bpy.data.scenes if s.name not in existing_scene_names
            ]
            if new_scenes:
                imported_scene = new_scenes[0]

        if imported_scene is None:
            self.report({"ERROR"}, f"Could not import scene from {blend_path.name}")
            return {"CANCELLED"}

        # Rename to clean descriptive title (e.g. "Dam Break (Demo)")
        desired_title = demo.get("scene_title", demo["title"])
        imported_scene.name = _unique_scene_name(desired_title, imported_scene)
        _migrate_appended_scene(imported_scene)

        wanted_backend = demo.get("surface_backend")
        if wanted_backend:
            # Carried on the scene so the request survives switching away and back.
            imported_scene[surface_backend.SCENE_KEY] = wanted_backend
        # Only now that the scene is in: a failed import leaves the backend as it was.
        backend_warning = _apply_demo_surface_backend(demo)
        if backend_warning:
            self.report({"WARNING"}, backend_warning)

        # Activate the new scene in the active window
        if hasattr(context, "window") and context.window is not None:
            context.window.scene = imported_scene

        # Ensure timeline starts at frame_start
        imported_scene.frame_current = imported_scene.frame_start
        # The demo files carry the absolute output path of the machine that
        # built them; render next to the artist's own .blend instead.
        imported_scene.render.filepath = demo_render_filepath(self.demo_id)

        scene_note = (
            "initial empty scene preserved"
            if was_empty
            else "previous scene preserved"
        )
        self.report(
            {"INFO"},
            f"Opened {demo['title']} in new scene '{imported_scene.name}' ({scene_note})",
        )
        return {"FINISHED"}


def _migrate_appended_scene(scene) -> None:
    """Run the pre-3.0 domain migration on an appended scene.

    ``load_post`` migrates files that are opened, not data appended from a
    library, so a demo saved before Resolution Divisions would otherwise come in
    at the default 64 divisions instead of its authored voxel size.
    """
    from .file_compat import migrate_domain_resolution

    migrate_domain_resolution(objects=tuple(scene.objects), scenes=(scene,))


def _demo_icon_kwargs(demo_id: str, pcoll) -> dict[str, Any]:
    """Thumbnail icon when a preview image is loaded, else the catalog's built-in icon."""
    if pcoll is not None and demo_id in pcoll:
        return {"icon_value": pcoll[demo_id].icon_id}
    return {"icon": DEMO_CATALOG[demo_id].get("icon", "MOD_FLUIDSIM")}


def _builtin_icon_value(name: str) -> int:
    """Blender's integer id for a built-in icon name, or 0 when it is not one."""
    try:
        items = _types.UILayout.bl_rna.functions["prop"].parameters["icon"].enum_items
        item = items.get(name)
        return int(item.value) if item is not None else 0
    except Exception:  # noqa: BLE001 - no RNA outside Blender
        return 0


# Tiles per row in the sidebar grid. Two fit the default sidebar width with
# room for a readable title under each thumbnail.
GALLERY_COLUMNS = 2
# Thumbnail size in icon units (one unit is 20 px at 1x UI scale).
GALLERY_TILE_SCALE = 5.0


def _draw_tile(layout, demo_id: str, meta: dict[str, Any], pcoll, available: bool) -> None:
    """One gallery tile: thumbnail, title button and a short subtitle."""
    tile = layout.box().column(align=True)
    icon = _demo_icon_kwargs(demo_id, pcoll)
    icon_value = icon.get("icon_value") or _builtin_icon_value(icon.get("icon", ""))
    if icon_value:
        thumb = tile.row()
        thumb.alignment = "CENTER"
        thumb.template_icon(icon_value=icon_value, scale=GALLERY_TILE_SCALE)
    button = tile.row(align=True)
    if available:
        # The thumbnail above already carries the picture; an icon here would only
        # squeeze the title in a two-column sidebar.
        op = button.operator("fluidsim.load_demo", text=meta["title"])
        op.demo_id = demo_id
    else:
        button.enabled = False
        button.label(text=f"{meta['title']} (file missing)", icon="ERROR")
    subtitle = tile.row()
    subtitle.active = False
    subtitle.alignment = "CENTER"
    subtitle.label(text=meta["subtitle"])


class FLUIDSIM_PT_demo_gallery(FluidSimView3DPanel, _Panel):
    """Thumbnail grid of every shipped demo in the FluidSim 3D View sidebar.

    Each tile shows the demo's thumbnail (or its icon when no thumbnail ships),
    an Open button and a one-line subtitle; the button's tooltip says what the
    demo shows. One tile that fails to draw is replaced by an error line instead
    of hiding the tiles after it. The panel hides itself when no demo files are
    on disk, so an install without them shows no dead UI.
    """

    bl_label = "Demo Gallery"
    bl_idname = "FLUIDSIM_PT_demo_gallery"
    bl_order = 8
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        if scene is None or getattr(scene, "fluidsim", None) is None:
            return False
        return _any_demo_available()

    def draw_header(self, context):
        self.layout.label(text="", icon="IMGDISPLAY")

    def draw(self, context):
        layout = self.layout
        pcoll = get_preview_collection()
        available = set(available_demo_ids())

        grid = layout.grid_flow(
            row_major=True, columns=GALLERY_COLUMNS, even_columns=True,
            even_rows=True, align=False)
        for demo_id, meta in DEMO_CATALOG.items():
            try:
                _draw_tile(grid, demo_id, meta, pcoll, demo_id in available)
            except Exception as exc:  # noqa: BLE001 - one bad tile must not hide the rest
                print(f"FluidSim: demo tile {demo_id!r} failed to draw: {exc!r}")
                grid.label(text=f"{meta.get('title', demo_id)}: cannot show", icon="ERROR")

        hint = layout.row()
        hint.active = False
        hint.label(text="Opens in a new scene.", icon="INFO")


PANEL_CLASSES = (
    FLUIDSIM_OT_load_demo,
    FLUIDSIM_PT_demo_gallery,
)


def register():
    from ..unregister_guard import class_registration

    previous_collection = _preview_collection
    added_icons = []
    with class_registration(PANEL_CLASSES):
        try:
            pcoll = get_preview_collection()
            if pcoll is not None:
                for demo_id in DEMO_CATALOG:
                    preview_path = resolve_demo_preview_path(demo_id)
                    if preview_path and preview_path.is_file() and demo_id not in pcoll:
                        try:
                            pcoll.load(demo_id, str(preview_path), "IMAGE")
                            added_icons.append(demo_id)
                        except Exception:
                            pass  # optional missing/unsupported preview image
        except Exception as exc:
            if previous_collection is None:
                cleanup_preview_icons()
            else:
                for demo_id in reversed(added_icons):
                    try:
                        del pcoll[demo_id]
                    except Exception as undo_exc:
                        exc.add_note(f"FluidSim preview icon rollback: {undo_exc!r}")
                        print(f"FluidSim: could not roll back preview icon: {undo_exc!r}")
            raise


def unregister():
    from ..unregister_guard import unregister_classes

    unregister_classes(PANEL_CLASSES)
    cleanup_preview_icons()
