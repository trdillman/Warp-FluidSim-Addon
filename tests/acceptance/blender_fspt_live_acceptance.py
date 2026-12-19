"""Windowed acceptance of the evaluated-mesh FSPT bridge on a saved FluidSim demo."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import os
import sys
import time
import traceback
from collections import Counter, deque
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
P1 = Path(__file__).with_name("blender_fspt_acceptance.py")
LIVE_STATES = 24
PAUSE_AFTER = 8
REFINED_SAMPLES = 8
MAX_REJECTED_IMAGE_BYTES = 64 * 1024 * 1024
FIXED_KEY_FIELDS = ("camera_digest", "width", "height", "max_bounces", "seed")


def record_key_mismatch_safely(recorder, prior, current, pixels):
    """Diagnostics must never replace the caller's original fixed-key rejection."""
    if recorder is None:
        return
    try:
        recorder(prior, current, pixels)
    except BaseException as exc:  # noqa: BLE001 - preserve the imminent fatal key assertion
        fallback = {"capture_complete": False, "recorder_error": f"{type(exc).__name__}: {exc}",
                    "expected_key": prior["telemetry"]["key"],
                    "actual_key": current["telemetry"]["key"]}
        try:
            print("FSPT-KEY-MISMATCH-RECORDER-ERROR", json.dumps(fallback), flush=True)
        except Exception:
            # The caller still executes its assertion if both persistence and
            # process-output streams are unavailable. No capture pass is claimed.
            pass


class FrozenSurfaceError(AssertionError):
    """Fresh solver metadata accompanied geometry that did not advance."""


def surface_digest(vertices, triangles):
    """Normalize concatenation offsets while retaining position and topology."""
    assert len(triangles), "The evaluated fluid surface has no triangles"
    digest = hashlib.sha256()
    digest.update(np.ascontiguousarray(triangles - triangles.min(), dtype="<i4").tobytes())
    digest.update(np.ascontiguousarray(vertices[triangles], dtype="<f4").tobytes())
    return digest.hexdigest()


def verify_advance(prior, current, prior_pixels, pixels):
    assert current["epoch"] == prior["epoch"], "The live sequence crossed a solver reset"
    for field in ("timeline_frame", "solver_frame", "generation", "state_revision"):
        assert current[field] > prior[field], f"Non-advancing {field}: {prior[field]} to {current[field]}"
    if current["geometry_sha256"] == prior["geometry_sha256"]:
        raise FrozenSurfaceError("solved state advanced but fluid geometry did not")
    assert pixels.shape == prior_pixels.shape, "Trace size changed within the live sequence"
    delta = float(np.mean(np.abs(pixels[..., :3] - prior_pixels[..., :3])))
    assert delta > 1e-6, f"The completed image remained unchanged: {delta:g}"
    return delta


def _arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--blend", type=Path, default=ROOT / "demos/dam_break.blend")
    parser.add_argument("--addon-root", type=Path, default=ROOT)
    parser.add_argument("--addon-module", default="fluidSim_warp_blender51")
    parser.add_argument("--deadline", type=float, default=360)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 0 < args.deadline <= 900:
        parser.error("--deadline must be positive and no greater than 900 seconds")
    return args


def _fixture_helpers():
    spec = importlib.util.spec_from_file_location("fspt_live_base_fixture", P1)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _prepare_fixture(bpy, base, scene):
    """Keep the original demo's domain, simulation values and source objects."""
    fs = scene.fluidsim
    fs.liquid_view_mode = "SURFACE"
    fs.view_surface = True
    fs.view_particles = False
    fs.show_whitewater = False
    fs.surface_attribute_mode = "NONE"
    fs.liquid_preview_enabled = False
    glass, node = base.material("FSPT cove water", "ShaderNodeBsdfGlass", (0.9, 0.98, 1.0))
    node.inputs["IOR"].default_value = 1.333
    fs.surface_material = glass

    terrain, _ = base.material("FSPT cove stone", "ShaderNodeBsdfDiffuse", (0.46, 0.31, 0.19))
    apron, _ = base.material("FSPT cove apron", "ShaderNodeBsdfDiffuse", (0.30, 0.40, 0.40))
    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.hide_render = obj.hide_viewport = True
        elif obj.type == "MESH" and not obj.name.startswith("FluidSim "):
            role = getattr(getattr(obj, "fluidsim", None), "role", "NONE")
            if role not in {"DOMAIN", "SOURCE", "SINK", "FORCE"}:
                # Retain owned mesh and collider IDs while replacing shader slots.
                mat = apron if "Apron" in obj.name else terrain
                if not len(obj.material_slots):
                    obj.data.materials.append(mat)
                for slot in obj.material_slots:
                    slot.link = "OBJECT"
                    slot.material = mat

    world = bpy.data.worlds.new("FSPT cove constant world")
    world.use_nodes = True
    sky = world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (0.23, 0.35, 0.60, 1)
    sky.inputs["Strength"].default_value = 1
    scene.world = world

    # Out of the camera view, a mesh emitter lights the rocks and water.
    emitter, node = base.material("FSPT cove soft light", "ShaderNodeEmission", (1.0, 0.79, 0.55))
    node.inputs["Strength"].default_value = 3.0
    mesh = bpy.data.meshes.new("FSPT cove soft light")
    mesh.from_pydata([(-1, -2, 4), (-1, 2, 4), (5, 2, 4), (5, -2, 4)], [], [(0, 1, 2, 3)])
    mesh.update()
    mesh.materials.append(emitter)
    scene.collection.objects.link(bpy.data.objects.new(mesh.name, mesh))

    assert scene.camera is not None, "The saved demo must supply its authored camera"
    scene.camera.data.clip_start = 0.1
    scene.camera.data.clip_end = 100
    scene.render.engine = base.ENGINE
    scene.sync_mode = "NONE"
    settings = scene.fspt
    settings.device = base.script_device()
    settings.viewport_samples = 1
    settings.resolution_percentage = 25
    settings.max_bounces = 6
    settings.seed = 31


def _domain_extraction_control(bpy, adapter, pending_settings):
    """Native ownership contrast: a NONE-role domain versus a NONE-role mesh."""
    window = bpy.context.window
    previous = window.scene
    scene = bpy.data.scenes.new("FSPT domain ownership control")
    objects, meshes = [], []
    try:
        window.scene = scene
        with pending_settings.suppress_callbacks(scene):
            scene.fluidsim.live = False
            scene.fluidsim.show_surface = False
            for name, offset in (("Control Domain", 0), ("Control ordinary mesh", 10)):
                mesh = bpy.data.meshes.new(name)
                mesh.from_pydata([(offset, 0, 0), (offset + 1, 0, 0), (offset, 1, 0)], [], [(0, 1, 2)])
                mesh.update()
                obj = bpy.data.objects.new(name, mesh)
                scene.collection.objects.link(obj)
                objects.append(obj)
                meshes.append(mesh)
            domain, ordinary = objects
            scene.fluidsim.domain_object = domain
            domain.display_type = "WIRE"
        bpy.context.view_layer.update()
        assert domain.fluidsim.role == ordinary.fluidsim.role == "NONE"
        assert domain.visible_get() and ordinary.visible_get()
        graph = bpy.context.evaluated_depsgraph_get()
        for viewport in (True, False):
            snapshot = adapter.extract_scene(graph, for_viewport=viewport)
            assert len(snapshot.triangles) == 1 and len(snapshot.vertices) == 3
            np.testing.assert_array_equal(snapshot.vertices, np.asarray(
                [(10, 0, 0), (11, 0, 0), (10, 1, 0)], dtype=np.float32))
        return {"domain_role": domain.fluidsim.role, "ordinary_role": ordinary.fluidsim.role,
                "domain_layer_visible": True, "ordinary_layer_visible": True,
                "viewport_triangles": 1, "final_triangles": 1,
                "ordinary_geometry_retained": True, "domain_geometry_omitted": True}
    finally:
        window.scene = previous
        for obj in objects:
            bpy.data.objects.remove(obj, do_unlink=True)
        for mesh in meshes:
            bpy.data.meshes.remove(mesh)
        bpy.data.scenes.remove(scene)


def _mesh_arrays(mesh):
    mesh.calc_loop_triangles()
    points = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", points.ravel())
    triangles = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", triangles.ravel())
    return points, triangles


def _evaluated_geometry(depsgraph, surface):
    evaluated = surface.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=False, depsgraph=depsgraph)
    try:
        points, triangles = _mesh_arrays(mesh)
        transform = np.asarray(evaluated.matrix_world, dtype=np.float64)
        points = (points @ transform[:3, :3].T + transform[:3, 3]).astype(np.float32)
        if np.linalg.det(transform[:3, :3]) < 0:
            triangles = triangles[:, [0, 2, 1]]
        return surface_digest(points, triangles), len(points), len(triangles)
    finally:
        evaluated.to_mesh_clear()


class LiveAcceptance:
    def __init__(self, bpy, base, args):
        self.bpy, self.base, self.args = bpy, base, args
        self.path = args.json_out.resolve()
        self.folder = self.path.with_name(self.path.stem + "-originals")
        self.started = time.monotonic()
        self.drop_counts = Counter()
        self.report = {"status": "RUNNING", "stage": "load", "frames": [], "controls": {},
                       "draw_observer": {"drops": self.drop_counts, "entered": 0, "matched": 0}}
        self.pending = deque(maxlen=4)
        self.last_draw_identity = None
        self.observer_error = None
        self.diagnostic_at = 0.0
        self.prior_pixels = None
        self.frozen_payload = None
        self.stage = "ready"
        self.playing_states = set()
        self.target_reused_frame = None
        self.last_observation_issue = None

    def prepare(self):
        bpy = self.bpy
        assert not bpy.app.background, "Requires a real Blender window"
        # This process owns a private profile. Prevent the ordinary startup
        # splash from obscuring retained runtime screenshots.
        bpy.context.preferences.view.show_splash = False
        bpy.context.preferences.use_preferences_save = False
        assert self.args.blend.is_file(), f"Missing authored demo: {self.args.blend}"
        self.folder.mkdir(parents=True, exist_ok=False)
        self.report.update(verifier_sha256=self.base.sha(Path(__file__)),
                           fixture_helper_sha256=self.base.sha(P1),
                           input_blend=str(self.args.blend.resolve()),
                           input_blend_sha256=self.base.sha(self.args.blend))
        self.addon = self.base.load_addon(self.args, self.report)

        def module(name):
            return importlib.import_module(f"{self.addon.__name__}.{name}")

        self.bridge = module("blender.scene_bridge")
        self.surface = module("blender.surface_publication")
        self.output = module("blender.output_publication")
        self.geometry_nodes = module("blender.geometry_nodes")
        self.pending_settings = module("blender.pending_settings")
        self.engine = module("blender.fspt_engine")
        self.report["runtime"] = self.base.runtime_info(self.addon)
        assert self.report["runtime"]["warp"] == "1.19.0", self.report["runtime"]
        self.report["controls"]["domain_ownership"] = _domain_extraction_control(
            bpy, module("blender.fspt_scene"), self.pending_settings)
        bpy.ops.wm.open_mainfile(filepath=str(self.args.blend.resolve()), load_ui=False)
        scene = bpy.context.scene
        assert scene.fluidsim.live and scene.frame_current == scene.frame_start
        assert not scene.fluidsim.cache_playback_enabled
        assert self.bridge.active_domain_settings(scene) is not None
        sources = [obj for obj in scene.objects if obj.fluidsim.role == "SOURCE" and obj.fluidsim.enabled]
        assert sources and any("DamBreak Source" in obj.name for obj in sources), "No enabled dam-break source"
        domain = self.bridge.active_domain_settings(scene)
        assert domain.surface_enabled and domain.live_surface_publish_cadence == 1
        self.report["demo"] = {"scene": scene.name, "start": scene.frame_start,
                               "sources": sorted(obj.name for obj in sources),
                               "voxel_size": domain.voxel_size,
                               "whitewater_simulation_enabled": domain.whitewater_enabled,
                               "hidden_presentation": ["points", "whitewater", "Blender light objects"]}
        self.report["demo"]["authored_output_visibility"] = self.output_visibility(scene)
        _prepare_fixture(bpy, self.base, scene)
        self.output.refresh_existing_output_settings(scene)
        self.report["demo"]["prepared_output_visibility"] = self.output_visibility(scene)
        self.prepared = self.folder / "dam_break-fspt-live.blend"
        assert bpy.ops.wm.save_as_mainfile(filepath=str(self.prepared), copy=True) == {"FINISHED"}
        self.report["prepared_blend"] = str(self.prepared)
        self.report["prepared_blend_sha256"] = self.base.sha(self.prepared)
        self.report["viewport"] = {"resolution_percentage": scene.fspt.resolution_percentage,
                                   "seed": scene.fspt.seed, "max_bounces": scene.fspt.max_bounces,
                                   "live_samples": 1, "paused_samples": REFINED_SAMPLES,
                                   "route": "EVALUATED_MESH"}
        self.draw_spy = patch.object(self.engine.FSPTRenderEngine, "view_draw", self.observe_draw())
        self.draw_spy.start()
        self.base.checkpoint(self.path, self.report, "viewport_setup")
        self.viewport()
        self.observer_start_draws = self.engine._DRAW_COUNT

    @property
    def scene(self):
        return self.bpy.context.scene

    def viewport(self):
        bpy = self.bpy
        self.window = bpy.context.window_manager.windows[0]
        self.area = next(area for area in self.window.screen.areas if area.type == "VIEW_3D")
        self.region = next(region for region in self.area.regions if region.type == "WINDOW")
        space = self.area.spaces.active
        space.overlay.show_overlays = False
        space.clip_start, space.clip_end = 0.1, 100
        space.region_3d.view_perspective = "CAMERA"
        space.shading.type = "RENDERED"
        self.area.tag_redraw()

    def observe_draw(self):
        original = self.engine.FSPTRenderEngine.view_draw

        def draw(renderer, context, depsgraph):
            before = self.engine._DRAW_COUNT
            original(renderer, context, depsgraph)
            if context.window != self.window or context.area != self.area or context.region != self.region:
                return
            if (self.stage not in {"live", "pause_base", "refine", "freeze_base", "freeze",
                                  "reused_frame", "reopen"} or self.observer_error):
                return
            self.report["draw_observer"]["entered"] += 1
            try:
                info = dict(self.engine.LAST_VIEWPORT_INFO)
                if info.get("status") != "COMPLETE" or self.engine._DRAW_COUNT <= before:
                    self.drop("draw_not_complete", info.get("error", info.get("reason")))
                    return
                view = getattr(renderer, "_view", None)
                frame = renderer._last_frame if view is None else view.presentable
                snapshot = renderer._snapshot if view is None else view.snapshot
                if frame is None or snapshot is None:
                    self.drop("draw_missing_owned_frame")
                    return
                identity = self.stage, frame.key, frame.samples
                if identity == self.last_draw_identity:
                    return
                observation = self.capture_draw(context, depsgraph, frame, snapshot, info)
                if observation is not None:
                    self.last_draw_identity = identity
                    if len(self.pending) == self.pending.maxlen:
                        self.drop("observer_backlog")
                    self.pending.append(observation)
                    self.report["draw_observer"]["matched"] += 1
            except Exception:
                self.observer_error = traceback.format_exc()

        return draw

    def drop(self, reason, detail=None):
        self.drop_counts[reason] += 1
        self.report["draw_observer"]["latest_drop"] = {"stage": self.stage, "reason": reason,
                                                        "detail": detail}

    def output_visibility(self, scene):
        layer = self.bpy.context.view_layer
        names = (self.output.SURFACE_NAME, self.output.PARTICLES_NAME, *self.output.WHITEWATER_OUTPUT_NAMES)
        outputs = {}
        for name in names:
            obj = self.output.output_object(scene, name, ensure=False)
            if obj is not None:
                outputs[name] = {"object_token": self.surface.id_token(obj),
                                 "hide_viewport": bool(obj.hide_viewport),
                                 "hide_render": bool(obj.hide_render),
                                 "layer_visible": bool(obj.visible_get(view_layer=layer))}
        return outputs

    def override(self):
        return self.bpy.context.temp_override(window=self.window, screen=self.window.screen,
                                              area=self.area, region=self.region)

    def play(self):
        assert not self.window.screen.is_animation_playing
        with self.override():
            assert self.bpy.ops.screen.animation_play() == {"FINISHED"}
        assert self.window.screen.is_animation_playing

    def pause(self):
        assert self.window.screen.is_animation_playing
        frame_before = int(self.window.scene.frame_current)
        with self.override():
            result = self.bpy.ops.screen.animation_cancel(restore_frame=False)
        receipt = {"stage": self.stage, "operator_result": sorted(result),
                   "playing_before": True,
                   "playing_after": bool(self.window.screen.is_animation_playing),
                   "frame_before": frame_before,
                   "frame_after": int(self.window.scene.frame_current)}
        self.report["controls"].setdefault("pause_transitions", []).append(receipt)
        # Blender's screen_animation_cancel_exec returns OPERATOR_PASS_THROUGH
        # after stopping playback. Its operator status is not the postcondition.
        assert not receipt["playing_after"], f"Playback did not stop: {receipt}"
        assert receipt["frame_after"] == frame_before, f"Pause restored a different frame: {receipt}"
        assert result in ({"FINISHED"}, {"PASS_THROUGH"}, {"CANCELLED"}), receipt

    def capture_draw(self, context, depsgraph, frame, snapshot, info):
        """Join evaluated geometry, submitted scene and image in the draw callback."""
        scene = getattr(depsgraph.scene, "original", depsgraph.scene)
        sess = self.bridge.session()
        publication = self.surface.current_surface_publication(scene)
        if not publication or not publication.visible or publication.triangle_count == 0:
            self.drop("no_visible_publication", int(scene.frame_current))
            return None
        assert tuple(info["key"]) == frame.key and info["samples"] == frame.samples
        if frame.publications != (publication,) or frame.scene_frame != scene.frame_current:
            self.drop("presentation_behind_publication",
                      {"presented_frame": frame.scene_frame, "current_frame": int(scene.frame_current),
                       "presented_generation": [stamp.generation for stamp in frame.publications],
                       "current_generation": publication.generation})
            return None
        if not sess.owns_scene(scene):
            self.drop("session_does_not_own_scene", int(scene.frame_current))
            return None
        solver = sess.solver
        if (publication.solver_frame != solver.frame
                or publication.state_revision != solver.liquid_state_revision
                or publication.source_timeline_frame != scene.frame_current):
            self.drop("solved_state_mismatch",
                      {"presented_solver_frame": publication.solver_frame, "solver_frame": solver.frame,
                       "presented_state_revision": publication.state_revision,
                       "state_revision": solver.liquid_state_revision,
                       "source_timeline_frame": publication.source_timeline_frame,
                       "current_frame": int(scene.frame_current)})
            return None
        self.base.validate_info(info)
        assert info["scene_frame"] == publication.timeline_frame == scene.frame_current
        assert publication.channel == "EVALUATED_MESH" and publication.source == "LIVE"
        sources = info.get("sources")
        assert sources and len(sources) == 1, "Presented telemetry has no submitted fluid source"
        for name in ("scene_token", "owner_token", "epoch", "channel", "generation", "source",
                     "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision"):
            assert json.dumps(sources[0][name]) == json.dumps(getattr(publication, name)), (
                f"Presented {name} did not match the submitted source")
        assert context.window.scene == scene
        assert snapshot.publications == frame.publications
        # Only the fluid uses glass in the prepared scene. Read exactly the
        # submitted face rows and compare to a separate evaluated mesh read.
        glass = [i for i, mat in enumerate(snapshot.materials) if mat.kind == "glass"]
        assert len(glass) == 1, f"Expected one identifiable fluid material, found {glass}"
        faces = snapshot.triangles[snapshot.material_indices == glass[0]]
        renderer_geometry = surface_digest(snapshot.vertices, faces)
        surface = self.output.output_object(scene, self.output.SURFACE_NAME, ensure=False)
        geometry, vertices, triangles = _evaluated_geometry(depsgraph, surface)
        assert geometry == renderer_geometry, "Submitted fluid is different from the current evaluated surface"
        assert triangles == len(faces) == publication.triangle_count
        pixels = np.array(frame.pixels, copy=True)
        assert pixels.ndim == 3 and pixels.shape[-1] == 4 and np.isfinite(pixels).all()
        row = {key: getattr(publication, key) for key in (
            "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision", "simulation_time", "epoch",
            "generation", "build_key", "channel", "source", "scene_token", "owner_token")}
        row.update(geometry_sha256=geometry, rendered_surface_sha256=renderer_geometry,
                   image_sha256=hashlib.sha256(pixels.tobytes()).hexdigest(),
                   evaluated_vertex_count=vertices, evaluated_triangle_count=triangles,
                   animation_playing=bool(context.window.screen.is_animation_playing), telemetry=info)
        if self.stage == "reopen":
            row["solver_particle_count"] = solver.particles.refresh_host_count()
        pixels.setflags(write=False)
        return row, pixels

    def observe(self, *, samples=1):
        while self.pending:
            result = self.pending.popleft()
            if result[0]["telemetry"]["samples"] == samples:
                return result
            self.drop("sample_target_not_reached", result[0]["telemetry"]["samples"])
        return None

    def change_stage(self, stage):
        self.pending.clear()
        self.stage = stage
        self.area.tag_redraw()

    def save_observation(self, label, row, pixels, *, screenshot=False):
        path = self.folder / f"{label}.npy"
        np.save(path, pixels, allow_pickle=False)
        row.update(raw_pixels=str(path), raw_pixels_sha256=self.base.sha(path))
        if screenshot:
            current = self.engine.LAST_VIEWPORT_INFO
            if (current.get("key") != row["telemetry"]["key"]
                    or current.get("samples") != row["telemetry"]["samples"]):
                row["screenshot_not_saved"] = "Playback presented a newer image before the screen capture"
                return
            path = self.folder / f"{label}-screenshot.png"
            with self.override():
                assert self.bpy.ops.screen.screenshot(filepath=str(path)) == {"FINISHED"}
            assert path.stat().st_size > 0
            row.update(screenshot=str(path), screenshot_sha256=self.base.sha(path))

    def record_key_mismatch(self, prior, current, pixels):
        """Persist the rejected immutable request before counting or cleanup."""
        expected = list(prior["telemetry"]["key"])
        actual = list(current["telemetry"]["key"])
        fields = list(FIXED_KEY_FIELDS)
        fields.extend(f"key_field_{i}" for i in range(6, max(len(expected), len(actual))))
        differences = {}
        for index, name in enumerate(fields, 1):
            before = expected[index] if index < len(expected) else None
            after = actual[index] if index < len(actual) else None
            if before != after:
                differences[name] = {"expected": before, "actual": after}
        names = ("timeline_frame", "source_timeline_frame", "solver_frame", "state_revision",
                 "simulation_time", "epoch", "generation", "build_key", "channel", "source",
                 "scene_token", "owner_token", "state_ready_at", "geometry_sha256",
                 "rendered_surface_sha256", "image_sha256", "presented_at_observer",
                 "requested_frame_at_draw", "publication_to_draw_seconds",
                 "solver_state_to_draw_seconds", "raw_pixels", "raw_pixels_sha256")
        receipt = {"schema_version": 1, "incident": "FSPT-KEY-001", "outcome": "REJECTED",
                   "stage": self.stage, "accepted_live_count": len(self.report.get("frames", ())),
                   "accepted_soak_count": self.report.get("soak", {}).get("new_states", 0),
                   "expected_key": expected, "actual_key": actual,
                   "expected_fixed_tail": expected[1:], "actual_fixed_tail": actual[1:],
                   "differing_fields": list(differences), "differences": differences,
                   "prior": {name: prior[name] for name in names if name in prior},
                   "candidate": {name: current[name] for name in names if name in current},
                   "persistence_errors": []}
        # Telemetry contains scalars/tuples. A JSON roundtrip severs every
        # mutable alias without consulting later Blender or renderer state.
        receipt = json.loads(json.dumps(receipt, default=str))
        self.report.setdefault("key_mismatches", []).append(receipt)
        output = {"status": "UNAVAILABLE", "reason": "Rejected pixels were not available"}
        receipt["rejected_output"] = output
        if isinstance(pixels, np.ndarray):
            output.update(shape=list(pixels.shape), dtype=str(pixels.dtype), bytes=int(pixels.nbytes))
            if pixels.nbytes > MAX_REJECTED_IMAGE_BYTES:
                output.update(status="OVER_BUDGET", reason="Rejected image exceeds the 64 MiB capture limit")
            else:
                path = self.folder / "rejected-key-mismatch.npy"
                try:
                    # Fresh owned run directories make this a one-shot artifact;
                    # never overwrite a retained prior rejection.
                    with path.open("xb") as handle:
                        np.save(handle, pixels, allow_pickle=False)
                    output.update(status="SAVED", path=str(path), sha256=self.base.sha(path))
                    output.pop("reason", None)
                except Exception as exc:
                    output.update(status="FAILED", reason=f"{type(exc).__name__}: {exc}")
        try:
            self.base.write_report(self.path, self.report)
        except Exception as exc:
            receipt["persistence_errors"].append(f"report: {type(exc).__name__}: {exc}")
        # The controller retains flushed stdout even when a Windows reader
        # denies report replacement. Emit only this compact request receipt.
        print("FSPT-KEY-MISMATCH", json.dumps(receipt, separators=(",", ":")), flush=True)

    def accept_live(self):
        result = self.observe()
        if result is None:
            self.area.tag_redraw()
            return
        row, pixels = result
        frames = self.report["frames"]
        if frames and row["state_revision"] <= frames[-1]["state_revision"]:
            return
        assert row["animation_playing"], "The state did not come from ordinary Blender GUI playback"
        if frames:
            if row["telemetry"]["key"][1:] != frames[-1]["telemetry"]["key"][1:]:
                record_key_mismatch_safely(self.record_key_mismatch, frames[-1], row, pixels)
            assert row["telemetry"]["key"][1:] == frames[-1]["telemetry"]["key"][1:], (
                "Visual proof must keep camera, resolution and trace settings fixed")
            row["image_mean_abs_delta"] = verify_advance(frames[-1], row, self.prior_pixels, pixels)
        identity = (row["epoch"], row["state_revision"])
        assert identity not in self.playing_states, "A solved state was counted twice"
        self.playing_states.add(identity)
        number = len(frames) + 1
        self.save_observation(f"live-{number:02d}", row, pixels, screenshot=number in {1, LIVE_STATES})
        self.prior_pixels = pixels
        frames.append(row)
        self.base.checkpoint(self.path, self.report, f"live_{number:02d}")

        if number == PAUSE_AFTER:
            self.pause()
            self.change_stage("pause_base")
        elif number == LIVE_STATES:
            self.pause()
            assert len({item["geometry_sha256"] for item in frames}) == LIVE_STATES
            assert len({item["image_sha256"] for item in frames}) == LIVE_STATES
            self.change_stage("freeze_base")

    def pause_baseline(self):
        result = self.observe()
        if result is None:
            self.area.tag_redraw()
            return
        row, pixels = result
        assert not row["animation_playing"]
        assert row["timeline_frame"] == self.scene.frame_current
        if self.stage == "pause_base":
            self.save_observation("paused-baseline", row, pixels)
            self.report["controls"]["paused_baseline"] = row
            self.scene.fspt.viewport_samples = REFINED_SAMPLES
            self.change_stage("refine")
        else:
            self.save_observation("frozen-baseline", row, pixels)
            self.freeze_reference = row, pixels
            self.start_freeze()

    def refine(self):
        result = self.observe(samples=REFINED_SAMPLES)
        if result is None:
            self.area.tag_redraw()
            return
        row, pixels = result
        live = self.report["controls"]["paused_baseline"]
        assert not row["animation_playing"]
        for key in ("timeline_frame", "solver_frame", "state_revision", "epoch", "generation",
                    "geometry_sha256"):
            assert row[key] == live[key], f"Paused refinement changed {key}"
        assert row["telemetry"]["key"] == live["telemetry"]["key"]
        assert row["telemetry"]["draw_count"] > live["telemetry"]["draw_count"]
        assert row["image_sha256"] != live["image_sha256"]
        self.save_observation("paused-refinement", row, pixels, screenshot=True)
        assert "screenshot" in row, "The paused refined image could not be captured"
        self.report["controls"]["pause_refine"] = row
        self.scene.fspt.viewport_samples = 1
        self.change_stage("live")
        self.play()

    def start_freeze(self):
        original = self.output.prepare_live_payload
        obj = self.output.output_object(self.scene, self.output.SURFACE_NAME, ensure=False)
        points, triangles = _mesh_arrays(obj.data)
        frozen_digest = surface_digest(points, triangles)
        self.fresh_payloads = []

        def freeze(*args, **kwargs):
            payload = original(*args, **kwargs)
            if not payload.publish_surface or not len(payload.surface_tris):
                return payload
            incoming = surface_digest(payload.surface_verts, payload.surface_tris)
            assert incoming != frozen_digest, "The injected fault must mask an actual surface change"
            self.fresh_payloads.append(incoming)
            # Real publication, real eligibility metadata, and a real FSPT
            # draw follow, but they carry the prior geometry and its counts.
            return replace(payload, surface_verts=points, surface_tris=triangles,
                           surface_attributes={})

        self.frozen_payload = patch.object(self.output, "prepare_live_payload", freeze)
        self.frozen_payload.start()
        self.change_stage("freeze")
        self.play()

    def reject_frozen(self):
        if not self.fresh_payloads:
            return
        row_pixels = self.observe()
        if row_pixels is None:
            self.area.tag_redraw()
            return
        row, pixels = row_pixels
        prior, prior_pixels = self.freeze_reference
        if row["state_revision"] <= prior["state_revision"]:
            return
        self.pause()
        self.frozen_payload.stop()
        self.frozen_payload = None
        try:
            verify_advance(prior, row, prior_pixels, pixels)
        except FrozenSurfaceError as error:
            assert row["image_sha256"] == prior["image_sha256"], "Frozen geometry changed fixed-seed pixels"
            self.save_observation("frozen-control", row, pixels)
            self.report["controls"]["freeze"] = {
                "rejected": str(error), "fault_hits": len(self.fresh_payloads),
                "suppressed_payload_geometry_sha256": self.fresh_payloads,
                "prior": prior, "observed": row}
        else:
            raise AssertionError("Accepted a surface after its publication geometry was frozen")
        self.change_stage("publication_controls")

    def publication_controls(self):
        scene, sess = self.scene, self.bridge.session()
        domain = self.bridge.active_domain_settings(scene)
        solver_frame = sess.solver.frame
        cadence = next(value for value in range(2, 9) if solver_frame % value)
        # Setup for the control only. The accepted 24 frames ran with the
        # demo's original cadence. Use public RNA, then verify the real policy.
        with self.pending_settings.suppress_callbacks(scene):
            domain.live_surface_publish_cadence = cadence
        assert not sess.solver.host_frame().should_publish_surface(cadence)
        original = self.output._swap_mesh
        target = self.output.output_object(scene, self.output.SURFACE_NAME, ensure=False)
        previous_geometry = surface_digest(*_mesh_arrays(target.data))
        observed_geometry = None

        class InjectedSurfaceMutation(RuntimeError):
            pass

        def fail_after_swap(obj, *args, **kwargs):
            nonlocal observed_geometry
            result = original(obj, *args, **kwargs)
            if obj == target:
                observed_geometry = surface_digest(*_mesh_arrays(obj.data))
                assert observed_geometry != previous_geometry, "The real mesh content did not change"
                raise InjectedSurfaceMutation("FSPT live acceptance after real surface mutation")
            return result

        with patch.object(self.output, "_swap_mesh", fail_after_swap):
            try:
                self.output.update_outputs(scene, sess, force_surface=True)
            except InjectedSurfaceMutation:
                pass
            else:
                raise AssertionError("Post-mutation fault did not reach the real mesh replacement")
        failed = self.surface.get_surface_state(scene)
        assert failed.quarantined and not failed.eligible
        assert self.surface.current_surface_publication(scene) is None
        self.output.update_outputs(scene, sess)
        skipped = self.surface.get_surface_state(scene)
        assert skipped.quarantined and not skipped.eligible
        assert skipped.committed == failed.committed
        assert self.surface.current_surface_publication(scene) is None
        self.output.update_outputs(scene, sess, force_surface=True)
        recovered = self.surface.current_surface_publication(scene)
        assert recovered is not None and not self.surface.get_surface_state(scene).quarantined
        assert recovered.generation > failed.committed.generation
        with self.pending_settings.suppress_callbacks(scene):
            domain.live_surface_publish_cadence = 1
        self.report["controls"]["mutation_cadence"] = {
            "fault": "InjectedSurfaceMutation", "solver_frame": solver_frame, "cadence": cadence,
            "failed": failed.status, "failed_reason": failed.reason, "skip": skipped.status,
            "skip_reason": skipped.reason, "prior_generation": failed.committed.generation,
            "previous_geometry": previous_geometry, "mutated_geometry": observed_geometry,
            "recovered_generation": recovered.generation}
        self.base.checkpoint(self.path, self.report, "sync_warning")

        def fail_sync(_scene):
            raise RuntimeError("FSPT live sync control")

        with patch.object(self.geometry_nodes, "sync_render_inputs", fail_sync):
            self.output.update_outputs(scene, sess, force_surface=True)
        warning = self.surface.get_surface_state(scene)
        assert warning.pending is not None and not warning.quarantined
        assert not warning.eligible and warning.status == "PENDING"
        assert "FSPT live sync control" in warning.reason
        assert self.surface.current_surface_publication(scene) is None
        self.output.refresh_existing_output_settings(scene)
        synced = self.surface.current_surface_publication(scene)
        assert synced == warning.pending
        assert sess.solver.frame == solver_frame, "Output controls advanced the simulation"
        self.report["controls"]["sync_warning"] = {
            "warning": warning.reason, "attempt": warning.attempt, "generation": synced.generation,
            "solver_frame": solver_frame}
        self.base.checkpoint(self.path, self.report, "rewind")
        self.target_reused_frame = self.report["frames"][0]
        scene.frame_set(scene.frame_start)
        current = self.surface.current_surface_publication(scene)
        assert current is None or current.epoch != synced.epoch, "Rewind retained the retired solver epoch"
        for frame in range(scene.frame_start + 1, self.target_reused_frame["timeline_frame"] + 1):
            scene.frame_set(frame)
        self.change_stage("reused_frame")

    def reject_reused_frame(self):
        result = self.observe()
        if result is None:
            self.area.tag_redraw()
            return
        row, pixels = result
        prior = self.target_reused_frame
        assert not row["animation_playing"]
        assert row["epoch"] != prior["epoch"], "Reset reused the prior solver epoch"
        assert row["timeline_frame"] == prior["timeline_frame"], "The repeated timeline label did not match"
        assert row["telemetry"]["key"] != prior["telemetry"]["key"], "Accepted an image from the old epoch"
        self.save_observation("reset-reused-frame", row, pixels, screenshot=True)
        self.report["controls"]["reset"] = {"prior": prior, "observed": row}
        self.base.checkpoint(self.path, self.report, "reopen")
        self.pending.clear()
        self.engine.LAST_VIEWPORT_INFO = {}
        assert self.bpy.ops.wm.open_mainfile(filepath=str(self.prepared), load_ui=False) == {"FINISHED"}
        assert self.scene.frame_current == self.scene.frame_start and self.scene.fluidsim.live
        self.viewport()
        self.change_stage("reopen_ready")

    def reopen(self):
        result = self.observe()
        if result is None:
            self.area.tag_redraw()
            return
        row, pixels = result
        particle_count = row["solver_particle_count"]
        assert row["animation_playing"] and particle_count > 0
        prior = self.report["controls"]["reset"]["observed"]
        assert row["epoch"] != prior["epoch"] or row["scene_token"] != prior["scene_token"]
        self.pause()
        self.save_observation("reopen-live", row, pixels, screenshot=True)
        self.report["controls"]["reopen"] = {"particle_count": particle_count, "observed": row}
        assert len(self.report["frames"]) == LIVE_STATES
        self.finish()

    def diagnostic(self):
        scene = self.scene
        sess = self.bridge.session()
        solver = sess.solver if sess.owns_scene(scene) else None
        state = self.surface.get_surface_state(scene)
        self.report["runtime_checkpoint"] = {
            "timeline_frame": int(scene.frame_current), "live_status": scene.fluidsim.status,
            "solver_frame": getattr(solver, "frame", None),
            "state_revision": getattr(solver, "liquid_state_revision", None),
            "surface": state.status, "surface_reason": state.reason,
            "surface_generation": state.committed.generation if state.committed else None,
            "surface_triangles": state.committed.triangle_count if state.committed else None,
            "output_visibility": self.output_visibility(scene),
            "presentation": dict(self.engine.LAST_VIEWPORT_INFO),
        }
        self.base.checkpoint(self.path, self.report, self.stage)

    def tick(self):
        try:
            if self.observer_error:
                raise RuntimeError(f"Completed draw could not be verified:\n{self.observer_error}")
            if (self.engine._DRAW_COUNT - self.observer_start_draws >= 10
                    and self.report["draw_observer"]["entered"] == 0):
                raise RuntimeError("Native draws did not reach the owned viewport observer")
            if time.monotonic() - self.started > self.args.deadline:
                self.diagnostic()
                raise TimeoutError(f"Timed out in {self.stage}: {self.engine.LAST_VIEWPORT_INFO!r}")
            if time.monotonic() >= self.diagnostic_at:
                self.diagnostic_at = time.monotonic() + 1
                self.diagnostic()
            if self.stage in {"live", "freeze", "reopen"}:
                assert self.scene.fluidsim.live, self.scene.fluidsim.status
                status = self.engine.LAST_VIEWPORT_INFO.get("status")
                if status == "ERROR":
                    issue = self.engine.LAST_VIEWPORT_INFO.get("error")
                    if issue != self.last_observation_issue:
                        self.last_observation_issue = issue
                        self.report["last_viewport_error"] = issue
                        self.base.checkpoint(self.path, self.report, self.stage)
            if self.stage in {"ready", "reopen_ready"}:
                self.change_stage("live" if self.stage == "ready" else "reopen")
                self.play()
            elif self.stage == "live":
                self.accept_live()
            elif self.stage in {"pause_base", "freeze_base"}:
                self.pause_baseline()
            elif self.stage == "refine":
                self.refine()
            elif self.stage == "freeze":
                self.reject_frozen()
            elif self.stage == "publication_controls":
                self.publication_controls()
            elif self.stage == "reused_frame":
                self.reject_reused_frame()
            elif self.stage == "reopen":
                self.reopen()
            if self.stage != "complete":
                return 0.005
        except BaseException:  # noqa: BLE001 - record failure and close this owned GUI process
            self.fail()
        return None

    def finish(self):
        self.draw_spy.stop()
        self.area.spaces.active.shading.type = "SOLID"
        self.scene.render.engine = "BLENDER_WORKBENCH"
        self.addon.unregister()
        self.stage = "complete"
        self.report.update(status="VERIFIED", stage=self.stage,
                           elapsed_seconds=time.monotonic() - self.started)
        self.base.write_report(self.path, self.report)
        print("FSPT-LIVE-ACCEPTANCE-PASS", self.path, flush=True)
        self.bpy.ops.wm.quit_blender()

    def fail(self):
        try:
            self.report.update(status="FAILED", stage=self.stage, error=traceback.format_exc())
            try:
                print("FSPT-LIVE-ACCEPTANCE-FAIL", self.report["error"], flush=True)
            except Exception as exc:
                self.report.setdefault("persistence_errors", []).append(
                    f"stdout: {type(exc).__name__}: {exc}")
            if self.frozen_payload is not None:
                try:
                    self.frozen_payload.stop()
                except BaseException as exc:  # noqa: BLE001 - cleanup cannot erase the original failure
                    self.report.setdefault("cleanup_errors", []).append(f"{type(exc).__name__}: {exc}")
            self.base.write_report(self.path, self.report)
        except Exception:
            traceback.print_exc(file=sys.stderr)
            sys.stderr.flush()
        finally:
            os._exit(1)


def main():
    import bpy

    args = _arguments()
    harness = LiveAcceptance(bpy, _fixture_helpers(), args)
    try:
        harness.prepare()
        bpy.app.timers.register(harness.tick, first_interval=0.05, persistent=True)
    except BaseException:  # noqa: BLE001 - record setup failure with an owned nonzero exit
        harness.fail()


if __name__ == "__main__":
    main()
