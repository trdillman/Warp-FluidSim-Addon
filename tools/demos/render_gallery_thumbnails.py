"""Render the Demo Gallery thumbnails from the live demos (needs a CUDA GPU).

Each demo is opened the way an artist opens it, through the gallery's own
``fluidsim.load_demo`` operator into an empty file, then advanced through the
real frame handlers (live solver, no cache) to a frame where the liquid is in
motion, and rendered with EEVEE from the demo camera. The PNGs land in
``fluidSim_warp_blender51/resources/demo_previews/<demo_id>.png``, which the
add-on ships and the gallery loads as tile thumbnails.

Run with Blender (one demo or all):
    blender --background --factory-startup --python tools/demos/render_gallery_thumbnails.py -- [demo_id ...]

Set ``BLENDER_USER_EXTENSIONS`` to a private folder as AGENTS.md asks for any
``--factory-startup`` run.
"""

from __future__ import annotations

import os
import sys
import time
from tempfile import TemporaryDirectory

import bpy

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.repo_addon_loader import enable_repo_addon

OUT_DIR = os.path.join(REPO, "fluidSim_warp_blender51", "resources", "demo_previews")
SIZE = 320
# Frames after frame_start to advance before the shot: each is a moment where
# the demo's feature is visible (measured on the shipped demos).
SHOT_FRAMES = {
    "dam_break": 36,
    "crown_splash": 14,
    "paddle_stir": 48,
    "chromatic_vortex": 72,
    "buoyancy_ladder": 60,
    "water_wheel": 60,
    "viscosity_race": 48,
    "deep_plunge": 24,
    "capillary_droplet": 60,
    "nets_showcase": 30,
}


def _eevee_engine() -> str:
    items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if name in items:
            return name
    return "BLENDER_WORKBENCH"


def _frame_camera(scene, demo_id: str) -> None:
    """Use the demo camera unless the tank blocks the view of the liquid."""
    if scene.camera is not None and demo_id != "paddle_stir":
        return
    from fluidSim_warp_blender51.blender.solver_settings import domain_bounds

    lo, hi = domain_bounds(scene)
    centre = [(a + b) * 0.5 for a, b in zip(lo, hi)]
    size = max(b - a for a, b in zip(lo, hi))
    data = bpy.data.cameras.new("Gallery Thumbnail Camera")
    cam = bpy.data.objects.new("Gallery Thumbnail Camera", data)
    scene.collection.objects.link(cam)
    if demo_id == "paddle_stir":
        cam.location = (centre[0] + size * 0.5, centre[1] - size * 0.6, centre[2] + size * 2.0)
    else:
        cam.location = (centre[0] + size * 1.1, centre[1] - size * 1.4, centre[2] + size * 0.9)
    direction = [c - p for c, p in zip(centre, cam.location)]
    from mathutils import Vector

    cam.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam


def _publish_thumbnail(render, path: str) -> None:
    # Stage on the checkout volume, outside the extension copied by packagers.
    # The previous thumbnail survives until a complete render is ready to publish.
    artifact_dir = os.path.join(REPO, "artifacts")
    os.makedirs(artifact_dir, exist_ok=True)
    with TemporaryDirectory(prefix="gallery-thumbnail-", dir=artifact_dir) as staging:
        staged = os.path.join(staging, os.path.basename(path))
        render.filepath = staged
        try:
            outcome = bpy.ops.render.render(write_still=True)
        finally:
            render.filepath = path
        if "FINISHED" not in outcome or not os.path.isfile(staged):
            raise RuntimeError(f"thumbnail render did not write an image: {outcome}")
        with open(staged, "rb") as image:
            signature = image.read(8)
            image.seek(max(8, os.fstat(image.fileno()).st_size - 12))
            footer = image.read()
        if signature != b"\x89PNG\r\n\x1a\n" or footer != b"\x00\x00\x00\x00IEND\xae\x42\x60\x82":
            raise RuntimeError("thumbnail render did not write a complete PNG")
        loaded = bpy.data.images.load(staged, check_existing=False)
        try:
            if tuple(loaded.size) != (SIZE, SIZE):
                raise RuntimeError("thumbnail render did not write a PNG at the gallery size")
        finally:
            bpy.data.images.remove(loaded)
        os.replace(staged, path)


def render_demo(demo_id: str) -> str:
    bpy.ops.wm.read_homefile(use_empty=True)
    enable_repo_addon(REPO, default_set=False, persistent=False)
    result = bpy.ops.fluidsim.load_demo(demo_id=demo_id)
    if "FINISHED" not in result:
        raise RuntimeError(f"{demo_id}: load_demo returned {result}")
    scene = bpy.context.window.scene if bpy.context.window else bpy.data.scenes[-1]
    from fluidSim_warp_blender51.blender import scene_bridge

    try:
        if not scene.fluidsim.live:
            scene.fluidsim.live = True
        start = scene.frame_start
        target = start + SHOT_FRAMES.get(demo_id, 40)
        began = time.perf_counter()
        for frame in range(start + 1, target + 1):
            scene.frame_set(frame)
        sess = scene_bridge.session()
        if not (sess.active and sess.frame_stats):
            raise RuntimeError(f"{demo_id}: live solver inactive at frame {target}")
        # Playback switches Live off when a frame is refused (for example a
        # capacity limit) but keeps the solver; that run stopped early.
        reached = int(getattr(sess, "last_frame", -1))
        if not scene.fluidsim.live or reached != target:
            raise RuntimeError(
                f"{demo_id}: simulation stopped early (live={scene.fluidsim.live}, "
                f"reached frame {reached} of {target}): {scene.fluidsim.status}")
        step_s = time.perf_counter() - began

        _frame_camera(scene, demo_id)
        render = scene.render
        render.engine = _eevee_engine()
        render.resolution_x = render.resolution_y = SIZE
        render.resolution_percentage = 100
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.film_transparent = False
        eevee = getattr(scene, "eevee", None)
        if eevee is not None and hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = 16
        os.makedirs(OUT_DIR, exist_ok=True)
        path = os.path.join(OUT_DIR, f"{demo_id}.png")
        _publish_thumbnail(render, path)
    finally:
        scene.fluidsim.live = False
    print(f"GALLERY-THUMBNAIL {demo_id} frame={target} sim_s={step_s:.1f} -> {path}")
    return path


def main(argv: list[str]) -> int:
    from fluidSim_warp_blender51.blender.demo_gallery import DEMO_CATALOG

    wanted = argv or list(DEMO_CATALOG)
    unknown = sorted(set(wanted) - set(DEMO_CATALOG))
    if unknown:
        print(f"unknown demo ids: {unknown}")
        return 2
    failures = []
    for demo_id in wanted:
        try:
            render_demo(demo_id)
        except Exception as exc:  # noqa: BLE001 - report every demo, then fail
            failures.append(demo_id)
            print(f"GALLERY-THUMBNAIL-FAIL {demo_id}: {exc!r}")
    if failures:
        print(f"GALLERY-THUMBNAILS-FAIL {failures}")
        return 1
    print("GALLERY-THUMBNAILS-PASS")
    return 0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    enable_repo_addon(REPO, default_set=False, persistent=False)
    sys.exit(main(args))
