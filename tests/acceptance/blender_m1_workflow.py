"""Installed FluidSim timeline and M1 water tracer lifecycle acceptance.

Run the play phase in an isolated Blender GUI, then reopen in a fresh process
with the same installed package. The PNGs come from the standalone M1 tracer;
the viewport still uses Blender's installed FluidSim Liquid Preview.

Install the archive into a fresh private profile and provision its certified
Warp wheel before launching. Run both phases with --addon-module,
--installed-root, --archive and --output. The play phase additionally needs
--input-blend pointing to the retained Dam Break demo. Require each phase's
JSON report to have passed=true and retain the launcher lease receipts.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
import traceback
import zipfile
from pathlib import Path, PurePosixPath

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_saved_preview_acceptance import _enable_installed_runtime, digest  # noqa: E402


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("play", "reopen"))
    parser.add_argument("--addon-module", required=True)
    parser.add_argument("--installed-root", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--input-blend", type=Path)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def verify_archive(path, installed):
    with zipfile.ZipFile(path) as archive:
        files = [name for name in archive.namelist() if not name.endswith("/")]
        assert len(files) == len(set(files)), "Duplicate archive members"
        assert {"blender_manifest.toml", "fspt_rt/tracer.py"}.issubset(files)
        expected = set(files)
        actual = {
            file.relative_to(installed).as_posix() for file in installed.rglob("*")
            if file.is_file() and "__pycache__" not in file.parts
        }
        assert actual == expected, f"Installed payload inventory differs: {sorted(actual ^ expected)}"
        for name in files:
            relative = PurePosixPath(name)
            assert not relative.is_absolute() and ".." not in relative.parts, name
            assert (installed / name).read_bytes() == archive.read(name), name
    return len(files)


def mesh_record(scene, output):
    obj = output.output_object(scene, output.SURFACE_NAME, ensure=False)
    if obj is None or not len(obj.data.polygons):
        return None
    mesh = obj.data
    coords = np.empty(3 * len(mesh.vertices), np.float32)
    vertices = np.empty(len(mesh.loops), np.int32)
    loops = np.empty(2 * len(mesh.polygons), np.int32)
    mesh.vertices.foreach_get("co", coords)
    mesh.loops.foreach_get("vertex_index", vertices)
    starts = np.empty(len(mesh.polygons), np.int32)
    sizes = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("loop_start", starts)
    mesh.polygons.foreach_get("loop_total", sizes)
    loops[::2] = starts
    loops[1::2] = sizes
    assert np.isfinite(coords).all(), "Surface has nonfinite vertices"
    return {"vertices": len(mesh.vertices), "faces": len(mesh.polygons),
            "sha256": digest(coords.tobytes() + vertices.tobytes() + loops.tobytes())}


def save_trace(pixels, path):
    height, width = pixels.shape[:2]
    image = bpy.data.images.new(path.stem, width, height, alpha=True)
    try:
        image.pixels.foreach_set((pixels.astype(np.float32) / 255.0).ravel())
        image.filepath_raw = str(path)
        image.file_format = "PNG"
        image.save()
    finally:
        bpy.data.images.remove(image)


class Probe:
    def __init__(self, args):
        self.args = args
        self.directory = args.output.resolve()
        self.blend = self.directory / "paused.blend"
        self.report = {"phase": args.phase, "passed": False, "playing": []}
        self.window = None

    def write_report(self):
        path = self.directory / (self.args.phase + ".json")
        path.write_text(json.dumps(self.report, indent=2) + "\n", encoding="utf-8")

    def module(self, name):
        return importlib.import_module(f"{self.args.addon_module}.{name}")

    def run(self):
        assert not bpy.app.background, "A native window is required for playback and capture"
        addon, self.wp, owned_site = _enable_installed_runtime(
            self.args.addon_module, self.args.installed_root.resolve()
        )
        self.bridge = self.module("blender.scene_bridge")
        self.output = self.module("blender.output_publication")
        self.handler = self.module("blender.liquid_preview.handler")
        self.observe_preview_draws()
        self.trace_scene = self.module("fspt_rt.scene")
        self.tracer_module = self.module("fspt_rt.tracer")
        assert self.wp.__version__ == self.module("version").CERTIFIED_WARP_VERSION
        self.report["identity"] = {
            "archive_sha256": digest(self.args.archive.read_bytes()),
            "installed_members_verified": verify_archive(self.args.archive, self.args.installed_root.resolve()),
            "addon": str(addon.__file__), "warp": self.wp.__version__,
            "warp_path": str(self.wp.__file__), "warp_owned_site": str(owned_site),
            "blender": bpy.app.version_string, "build": bpy.app.build_hash.decode(),
        }
        if self.args.phase == "play":
            assert self.args.input_blend and self.args.input_blend.is_file()
            bpy.ops.wm.open_mainfile(filepath=str(self.args.input_blend.resolve()))
        else:
            self.before = json.loads((self.directory / "play.json").read_text(encoding="utf-8"))
            assert self.before["passed"], "The playback phase did not pass"
            assert self.before["identity"] == self.report["identity"], "Runtime identity changed"
            assert self.before["blend_sha256"] == digest(self.blend.read_bytes()), "Saved blend changed"
            bpy.ops.wm.open_mainfile(filepath=str(self.blend))
        self.scene = bpy.context.scene
        self.window = next(window for window in bpy.context.window_manager.windows
                           if window.scene == self.scene)
        self.area = next(area for area in self.window.screen.areas if area.type == "VIEW_3D")
        self.region = next(region for region in self.area.regions if region.type == "WINDOW")
        self.deadline = time.monotonic() + 120.0
        timer = self.start_playing if self.args.phase == "play" else self.check_reopen
        bpy.app.timers.register(self.guarded(timer), first_interval=1.0)

    def observe_preview_draws(self):
        renderer = self.module("blender.liquid_preview.passes").LiquidPreviewRenderer
        draw = renderer.draw
        self.drawn = None

        def observe(instance, record, **kwargs):
            rendered = draw(instance, record, **kwargs)
            if rendered:
                self.drawn = (record.scene_key, record.frame_id, record.particle_count)
            return rendered

        renderer.draw = observe

    def current_preview(self):
        assert self.handler.failure() is None, self.handler.failure()
        assert self.handler.is_draw_registered(), "Liquid Preview handler was not restored"
        record = self.output.latest_published_points()
        if record is None or record.particle_count <= 0:
            return None
        key = (record.scene_key, record.frame_id, record.particle_count)
        if self.drawn != key or record.scene_key != self.scene.as_pointer():
            return None
        return {"particle_count": record.particle_count,
                "positions_sha256": digest(np.asarray(record.host_positions(), dtype=np.float32).tobytes())}

    def override(self):
        return bpy.context.temp_override(window=self.window, screen=self.window.screen,
                                         area=self.area, region=self.region)

    def guarded(self, callback):
        def run():
            try:
                assert time.monotonic() < self.deadline, "Timed out waiting for advancing geometry"
                return callback()
            except Exception:
                self.fail()
                return None
        return run

    def fail(self):
        self.report["error"] = traceback.format_exc()
        self.write_report()
        print(self.report["error"], flush=True)
        sys.stdout.flush()
        sys.stderr.flush()
        bpy.ops.wm.quit_blender()

    def capture(self, filename):
        path = self.directory / filename
        with self.override():
            assert bpy.ops.screen.screenshot(filepath=str(path)) == {"FINISHED"}
        assert path.is_file() and path.stat().st_size > 0

    def start_playing(self):
        fs = self.scene.fluidsim
        fs.liquid_view_mode = "SURFACE"
        fs.liquid_display_mode = "PREVIEW"
        domain = self.bridge.active_domain_settings(self.scene)
        assert domain is not None
        domain.surface_enabled = True
        self.camera = self.trace_scene.collect_camera(self.scene)
        with self.override():
            graph = bpy.context.evaluated_depsgraph_get()
            self.static = self.trace_scene.collect_static(graph)
            self.lamps = self.trace_scene.collect_lamps(graph)
            self.world = self.trace_scene.collect_world(self.scene)
            fs.live = True
            assert bpy.ops.screen.animation_play() == {"FINISHED"}
        self.tracer = None
        bpy.app.timers.register(self.guarded(self.poll), first_interval=0.25)

    def trace(self, solver, name, exclude_water=False):
        if self.tracer is None:
            self.tracer = self.tracer_module.WaterTracer(
                self.wp.get_device(solver.device), 640, 360,
                self.tracer_module.TracerSettings(internal_scale=1.0),
            )
            self.tracer.set_static(self.static)
            self.tracer.set_world(self.world, self.lamps)
        self.tracer.set_water(self.trace_scene.collect_water(self.scene))
        snapshot = self.tracer.bind_render_sdf(solver.surface)
        assert snapshot.active_leaves > 0, "Empty rendered SDF"
        self.tracer.frame_index = 0  # Fixed seed for wet/dry and pause comparisons.
        self.tracer.render(self.camera)
        self.wp.synchronize_device(solver.device)
        pixels = self.tracer.rgba8().copy()
        assert np.ptp(pixels[:, :, :3]) > 0, "Blank output"
        result = {"trace_sha256": digest(pixels.tobytes()), "sdf_leaves": snapshot.active_leaves}
        if exclude_water:
            self.tracer.set_sdf(None)
            self.tracer.frame_index = 0
            self.tracer.render(self.camera)
            self.wp.synchronize_device(solver.device)
            dry = self.tracer.rgba8().copy()
            assert np.any(pixels[:, :, :3] != dry[:, :, :3]), "Water has no visible effect"
            save_trace(dry, self.directory / "dry-control.png")
        save_trace(pixels, self.directory / f"{name}.png")
        return result

    def poll(self):
        assert self.window.screen.is_animation_playing, "Timeline stopped unexpectedly"
        sess = self.bridge.session()
        self.report["last_playback_observation"] = {
            "scene_frame": self.scene.frame_current,
            "solver_frame": int(sess.solver.frame) if sess.active else None,
            "status": self.scene.fluidsim.status,
        }
        assert not sess.error, sess.error
        if not sess.active or sess.solver.frame < 2:
            return 0.25
        solver = sess.solver
        samples = self.report["playing"]
        if samples:
            previous = samples[-1]
            if (solver.frame <= previous["solver_frame"]
                    or self.scene.frame_current <= previous["scene_frame"]):
                return 0.25
        assert self.wp.get_device(solver.device).is_cuda
        samples.append({"solver_frame": int(solver.frame), "scene_frame": self.scene.frame_current,
                        "device": str(solver.device),
                        **self.trace(solver, f"playing-{len(samples) + 1}", exclude_water=not samples)})
        if len(samples) < 3:
            return 0.25
        assert len({item["trace_sha256"] for item in samples}) == len(samples), "Tracer shows stale pixels"
        self.capture("playing-viewport.png")
        with self.override():
            result = bpy.ops.screen.animation_cancel(restore_frame=False)
        self.report["animation_cancel_result"] = sorted(result)
        bpy.app.timers.register(self.guarded(self.check_paused), first_interval=0.25)

    def check_paused(self):
        if self.window.screen.is_animation_playing:
            return 0.25
        last = self.report["playing"][-1]
        sess = self.bridge.session()
        assert sess.active and int(sess.solver.frame) == last["solver_frame"], (
            "Pause changed the solved frame"
        )
        assert self.scene.frame_current == last["scene_frame"], "Pause changed the timeline frame"
        mesh = mesh_record(self.scene, self.output)
        if mesh is None:
            return 0.25
        paused = self.report["paused"] = {
            "scene_frame": self.scene.frame_current, "mesh": mesh,
            **self.trace(sess.solver, "paused-trace"),
        }
        assert paused["trace_sha256"] == last["trace_sha256"], "Pause changed the tracer pixels"
        bpy.app.timers.register(self.guarded(self.save_paused), first_interval=0.25)

    def save_paused(self):
        assert not self.window.screen.is_animation_playing
        preview = self.current_preview()
        if preview is None:
            return 0.25
        self.report["paused"]["preview"] = preview
        self.capture("paused-viewport.png")
        assert bpy.ops.wm.save_as_mainfile(filepath=str(self.blend), check_existing=False) == {"FINISHED"}
        self.report["blend_sha256"] = digest(self.blend.read_bytes())
        self.finish()

    def check_reopen(self):
        assert not self.bridge.session().active, "Reopen started a new solver"
        fs = self.scene.fluidsim
        assert fs.liquid_display_mode == "PREVIEW" and fs.liquid_preview_enabled
        assert fs.liquid_view_mode == "SURFACE" and fs.show_surface
        record = mesh_record(self.scene, self.output)
        paused = self.before["paused"]
        assert self.scene.frame_current == paused["scene_frame"], "Reopen changed timeline frame"
        assert record == paused["mesh"], "Reopen changed the saved surface mesh"
        preview = self.current_preview()
        if preview is None:
            return 0.25
        assert preview == paused["preview"], "Reopen changed the preview payload"
        self.capture("reopened-preview-viewport.png")
        self.report.update({"scene_frame": self.scene.frame_current, "mesh": record, "preview": preview,
                            "blend_sha256": self.before["blend_sha256"]})
        fs.liquid_display_mode = "SURFACE"
        bpy.app.timers.register(self.guarded(self.capture_reopened_surface), first_interval=0.25)

    def capture_reopened_surface(self):
        surface = self.output.output_object(self.scene, self.output.SURFACE_NAME, ensure=False)
        assert surface.visible_get(view_layer=self.window.view_layer, viewport=self.area.spaces.active), (
            "Surface mode left the restored mesh hidden in the active viewport"
        )
        self.capture("reopened-surface-viewport.png")
        self.report["surface_displayed"] = True
        self.finish()

    def finish(self):
        self.report["passed"] = True
        self.write_report()
        print("M1-WORKFLOW-PASS", self.args.phase, flush=True)
        bpy.ops.wm.quit_blender()


if __name__ == "__main__":
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    probe = Probe(args)
    try:
        probe.run()
    except Exception:
        probe.fail()
