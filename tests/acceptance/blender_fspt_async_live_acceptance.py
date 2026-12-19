"""Asynchronous live FSPT proof joined to independently audited capture geometry.

The original reference verifier remains strict about the current draw-time
generation. This verifier checks actual evaluated geometry at capture, retains
only its immutable audit receipt, and joins that receipt to the snapshot that
produced an actually presented image. The image's source labels never advance.
"""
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
import weakref
from collections import Counter, OrderedDict, deque
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import local
from unittest.mock import patch

import numpy as np

REFERENCE = Path(__file__).with_name("blender_fspt_live_acceptance.py")
spec = importlib.util.spec_from_file_location("fspt_live_reference", REFERENCE)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


class GeometryAuditWorker:
    """Main-thread-owned bounded queue; workers receive no Blender objects."""

    def __init__(self, check, max_bytes=256 * 1024 * 1024):
        self.check = check
        self.max_bytes = max_bytes
        self.reserved_bytes = 0
        self.jobs = {}
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="fspt-independent-audit")
        self.closed = False

    def available(self, size):
        return (not self.closed and size >= 0 and len(self.jobs) < 2
                and self.reserved_bytes + size <= self.max_bytes)

    def submit(self, key, size, *payload):
        if key in self.jobs or not self.available(size):
            return False
        future = self.executor.submit(self.check, *payload)
        self.jobs[key] = future, size
        self.reserved_bytes += size
        return True

    def poll(self):
        completed = {}
        for key, (future, size) in tuple(self.jobs.items()):
            if future.done():
                del self.jobs[key]
                self.reserved_bytes -= size
                completed[key] = future.result()  # Failed checks must remain fatal.
        return completed

    def close(self):
        self.closed = True
        self.executor.shutdown(wait=True, cancel_futures=False)


def checked_geometry_audit(snapshot, points, faces, metadata):
    """Only immutable CPU arrays and scalar metadata cross the worker boundary."""
    geometry = reference.surface_digest(points, faces)
    submitted, submitted_triangles = fluid_geometry(snapshot)
    assert geometry == submitted, "Captured FSPT fluid differs from independent evaluated mesh read"
    assert len(faces) == submitted_triangles
    return dict(metadata, snapshot_digest=snapshot.digest, geometry_sha256=geometry,
                submitted_geometry_sha256=submitted, evaluated_vertex_count=len(points),
                evaluated_triangle_count=len(faces))


def independent_arrays(depsgraph, surface, *, max_vertices, max_faces):
    """Read and release evaluated Blender data on the calling main thread."""
    evaluated = surface.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=False, depsgraph=depsgraph)
    try:
        mesh.calc_loop_triangles()
        assert len(mesh.vertices) <= max_vertices and len(mesh.loop_triangles) <= max_faces, (
            "Independent evaluated mesh exceeds audit reservation")
        points = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        faces = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
        mesh.vertices.foreach_get("co", points.ravel())
        mesh.loop_triangles.foreach_get("vertices", faces.ravel())
        transform = np.asarray(evaluated.matrix_world, dtype=np.float64)
        points = (points @ transform[:3, :3].T + transform[:3, 3]).astype(np.float32)
        if np.linalg.det(transform[:3, :3]) < 0:
            faces = faces[:, [0, 2, 1]]
        # A bytes owner prevents even setflags(write=True) from mutating a job.
        return tuple(np.frombuffer(a.tobytes(), dtype=a.dtype).reshape(a.shape) for a in (points, faces))
    finally:
        evaluated.to_mesh_clear()


def audit_reservation(snapshot):
    # Cover float64 transform temporaries, float32 cast, immutable copies,
    # shared snapshot owners and triangle-expanded hashing scratch. This is
    # an array budget, not a bound on Blender's mesh owner or process RSS.
    return 128 * (snapshot.vertices.nbytes // 12) + 192 * len(snapshot.triangles)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--blend", type=Path, default=reference.ROOT / "demos/dam_break.blend")
    parser.add_argument("--addon-root", type=Path, default=reference.ROOT)
    parser.add_argument("--addon-module", default="fluidSim_warp_blender51")
    parser.add_argument("--states", type=int, default=240)
    parser.add_argument("--soak-seconds", type=float, default=0)
    parser.add_argument("--deadline", type=float, default=900)
    parser.add_argument("--audit-worker", action="store_true",
                        help="Experimental bounded immutable-copy independent geometry audit")
    parser.add_argument("--visibility-trace", action="store_true",
                        help="Record bounded owned-view callback evidence; not a continuous-visible pass")
    parser.add_argument("--visibility-trace-events", type=int, default=8192)
    parser.add_argument("--visibility-screen-seconds", type=float, default=0.0,
                        help="Optional original PNG sampling window, at most 30 seconds")
    parser.add_argument("--visibility-screen-interval", type=float, default=0.5)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 24 <= args.states <= 600 or not 0 <= args.soak_seconds <= 600 or not 0 < args.deadline <= 3600:
        parser.error("states must be 24..600, soak 0..600 seconds and deadline 0..3600 seconds")
    if (not 32 <= args.visibility_trace_events <= 16384
            or not 0 <= args.visibility_screen_seconds <= 30
            or not 0.25 <= args.visibility_screen_interval <= 5):
        parser.error("visibility trace events must be 32..16384, screen seconds 0..30 and interval 0.25..5")
    if args.visibility_screen_seconds and not args.visibility_trace:
        parser.error("screen sampling requires --visibility-trace")
    if args.soak_seconds and args.deadline <= args.soak_seconds:
        parser.error("deadline must leave time for the live controls before the soak")
    return args


def fluid_geometry(snapshot):
    glass = [i for i, material in enumerate(snapshot.materials) if material.kind == "glass"]
    assert len(glass) == 1, f"Expected exactly one identifiable fluid material, found {glass}"
    faces = snapshot.triangles[snapshot.material_indices == glass[0]]
    return reference.surface_digest(snapshot.vertices, faces), len(faces)


def join_geometry_audit(snapshot, audits):
    audit = audits.get(snapshot.digest)
    assert audit is not None, "Presented snapshot has no independent evaluated-geometry capture audit"
    if "submitted_geometry_sha256" in audit:
        assert audit["snapshot_digest"] == snapshot.digest, "Audit belongs to another immutable snapshot"
        actual, triangles = audit["submitted_geometry_sha256"], audit["evaluated_triangle_count"]
    else:
        actual, triangles = fluid_geometry(snapshot)
    assert actual == audit["geometry_sha256"], "Presented fluid differs from independently audited evaluated geometry"
    assert triangles == audit["evaluated_triangle_count"], "Presented triangle count differs from capture audit"
    return audit


def verify_soak_advance(prior, current, prior_pixels, pixels, *, record_key_mismatch=None):
    assert current["epoch"] == prior["epoch"], "Soak crossed a solver epoch"
    for name in ("timeline_frame", "solver_frame", "state_revision", "generation"):
        assert current[name] > prior[name], f"Soak did not advance {name}"
    if current["telemetry"]["key"][1:] != prior["telemetry"]["key"][1:]:
        reference.record_key_mismatch_safely(record_key_mismatch, prior, current, pixels)
    assert current["telemetry"]["key"][1:] == prior["telemetry"]["key"][1:], "Soak changed its ray/quality settings"
    assert pixels.shape == prior_pixels.shape and np.isfinite(pixels).all()
    delta = float(np.mean(np.abs(pixels[..., :3] - prior_pixels[..., :3])))
    if current["geometry_sha256"] != prior["geometry_sha256"]:
        assert delta > 1e-6, "Soak changed audited geometry but completed pixels remained frozen"
    return delta



class VisibilityObserver:
    """Optional verifier observations; all timings are CPU callback boundaries."""

    def __init__(self, run, *, max_events=8192, screen_seconds=0.0, screen_interval=0.5):
        self.run, self.clock = run, time.monotonic
        helper = Path(__file__).with_name("fspt_visibility_trace.py")
        spec = importlib.util.spec_from_file_location("fspt_visibility_trace", helper)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.helper_path = helper
        self.trace = module.VisibilityTrace(max_events=max_events, max_draw_gap_seconds=0.25)
        self.local = local()
        self.renderer = None
        self.latest_draw = self.current_draw = None
        self.current_request = None
        self.stopped = False
        self.stopped_at = None
        self.raw_path = run.path.with_name(run.path.stem + "-visibility-trace.json")
        self.raw_trace = {"status": "PENDING", "path": str(self.raw_path)}
        self.raw_attempted = False
        self.requests = deque(maxlen=64)
        self.request_count = 0
        self.timings, self.timing_events = {}, deque(maxlen=512)
        self.timing_count = 0
        self.errors, self.error_count = deque(maxlen=16), 0
        self.captures, self.capture_count = deque(maxlen=128), 0
        self.screen_seconds, self.screen_interval = screen_seconds, screen_interval
        self.screen_started = self.screen_next = self.screen_finished = None
        self.screen_attempts = 0
        self.screen_status = "PENDING" if screen_seconds else "NOT_REQUESTED"
        self.journal = module.VisibilityJournal(
            run.path.with_name(run.path.stem + "-visibility-journal.jsonl"),
            clock=lambda: self.clock(), header={
                "run_report_path": str(run.path), "pid": os.getpid(),
                "helper_sha256": hashlib.sha256(helper.read_bytes()).hexdigest(),
                "settings": {"trace_events": max_events, "draw_gap_seconds": 0.25,
                             "screen_seconds": screen_seconds, "screen_interval": screen_interval},
                "age_clocks": ["publication_age_seconds", "solver_state_age_seconds"],
                "scope": "host callback receipts; graphics completion and scan-out unmeasured"})
        self.trace.event_sink = lambda event: self.journal.enqueue(event["kind"], event)
        self.journal_next_flush = 0.0

    @staticmethod
    def copy(value):
        return json.loads(json.dumps(value, allow_nan=False))

    def safe(self, operation, function, *args, **kwargs):
        """Diagnostic failures cannot replace a product exception or key assertion."""
        try:
            return function(*args, **kwargs)
        except BaseException as exc:  # Diagnostic hooks cannot replace an active product failure.
            self.error_count += 1
            self.errors.append({"operation": operation, "error": f"{type(exc).__name__}: {exc}"[:2048]})
            try:
                if not self.stopped:
                    self.trace.mark_coverage_gap(reason=f"visibility observer failed: {operation}")
            except BaseException:  # The diagnostic fallback has the same failure-preservation boundary.
                pass
            return None

    def identity(self, renderer=None):
        result = {name: getattr(self.run, name).as_pointer() for name in ("window", "area", "region")}
        if renderer is not None:
            result["renderer"] = id(renderer)
        return result

    def owns(self, context):
        return all(getattr(context, name, None) == getattr(self.run, name, None)
                   for name in ("window", "area", "region"))

    @contextmanager
    def scope(self, renderer):
        previous = getattr(self.local, "renderer", None)
        self.local.renderer = renderer
        try:
            yield
        finally:
            self.local.renderer = previous

    @property
    def active_owner(self):
        return not self.stopped and getattr(self.local, "renderer", None) is not None

    def remember(self, renderer):
        self.renderer = weakref.ref(renderer)

    def timed(self, boundary, function, *args, **kwargs):
        started, failure, result = self.clock(), None, None
        try:
            result = function(*args, **kwargs)
            return result
        except BaseException as exc:
            failure = f"{type(exc).__name__}: {exc}"[:1024]
            raise
        finally:
            finished = self.clock()
            detail = {"error": failure}
            if boundary == "backend_collect":
                detail["result"] = "error" if failure else ("pending" if result is None else "completed")
            elif boundary == "backend_submit":
                detail["admitted"] = bool(result)
            self.safe("cpu_timing", self.record_timing, boundary, started, finished, detail)

    def record_timing(self, boundary, started, finished, detail=None):
        duration = finished - started
        summary = self.timings.setdefault(boundary, {"count": 0, "total_seconds": 0.0,
                                                     "maximum_seconds": 0.0})
        summary["count"] += 1
        summary["total_seconds"] += duration
        summary["maximum_seconds"] = max(summary["maximum_seconds"], duration)
        self.timing_count += 1
        event = {"boundary": boundary, "stage": self.run.stage, "started_at": started,
                 "finished_at": finished, "duration_seconds": duration, "detail": detail}
        self.timing_events.append(event)
        if not self.stopped:
            self.journal.enqueue("cpu_timing", event)

    @staticmethod
    def sources(stamps):
        fields = ("scene_token", "owner_token", "epoch", "channel", "generation", "source",
                  "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision",
                  "state_ready_at", "captured_at", "published_at")
        return [{name: getattr(stamp, name, None) for name in fields} for stamp in tuple(stamps or ())[:4]]

    def keys(self, renderer):
        try:
            view = renderer._view
            backend = getattr(view, "backend", None)
            job = getattr(backend, "_job", None)
            texture = getattr(renderer, "_texture_frame", None)
            frame = getattr(view, "presentable", None)
            return {"request_key": getattr(view, "key", None),
                    "submitted_key": getattr(job, "key", None),
                    "presentable_key": getattr(frame, "key", None),
                    "displayed_key": getattr(texture, "key", None)}
        except ReferenceError as exc:
            return {"unavailable": str(exc)}

    def observe_request(self, renderer, context, scene, request):
        if self.stopped or not self.owns(context):
            return
        self.remember(renderer)
        data = context.region_data
        native = {
            "raw_region_size": [int(context.region.width), int(context.region.height)],
            "resolution_percentage": int(scene.fspt.resolution_percentage),
            "requested_size": [int(request.width), int(request.height)],
            "camera_digest": request.camera.digest,
            "inverse_view_projection": np.asarray(request.camera.inverse_view_projection).tolist(),
            "perspective_matrix": np.asarray(data.perspective_matrix, dtype=float).tolist(),
            "view_perspective": str(data.view_perspective),
            "view_camera_zoom": float(data.view_camera_zoom),
            "view_camera_offset": list(data.view_camera_offset),
            "target_samples": int(request.target_samples), "max_bounces": int(request.max_bounces),
            "seed": int(request.seed), "device": str(request.device),
        }
        native = self.copy(native)
        if native != self.current_request:
            changed = [name for name in native if self.current_request is None
                       or native[name] != self.current_request.get(name)]
            self.request_count += 1
            self.requests.append({"observed_at": self.clock(), "stage": self.run.stage,
                                  "view_identity": self.identity(renderer),
                                  "changed_fields": changed, "context": native})
            self.journal.enqueue("request_change", self.requests[-1])
            self.current_request = native

    def request_context(self, renderer):
        return self.copy(dict(self.current_request or {}, **self.keys(renderer)))

    @staticmethod
    def state(info):
        return info.get("presentation", {}).get("status") if info.get("status") == "COMPLETE" else info.get("status")

    def observe_draw(self, renderer, context, started, finished):
        # A failed recorder must never leave the previous frame as this draw.
        self.latest_draw = self.current_draw = None
        if self.stopped:
            return
        self.remember(renderer)
        info = dict(renderer._view_info)
        state = self.state(info)
        if state not in {"CURRENT", "RETAINED", "WAITING", "ERROR"}:
            self.latest_draw = None
            self.trace.mark_coverage_gap(reason="owned draw lacks recognized presentation metadata")
            return
        presentation = info.get("presentation", {})
        request = self.request_context(renderer)
        identity = self.identity(renderer)
        self.current_draw = self.copy({
            "draw_started_at": started, "observed_at": finished, "state": state,
            "key": info.get("key"), "samples": info.get("samples"),
            "source_identity": info.get("sources"), "view_identity": identity,
            "native_request_context": request})
        sequence = self.trace.record_draw(
            observed_at=finished, state=state, stage=self.run.stage, view_identity=identity,
            request_identity=request, source_identity=info.get("sources"),
            publication_age_seconds=presentation.get("publication_age_seconds"),
            solver_state_age_seconds=presentation.get("solver_state_age_seconds"),
            reason=info.get("reason", info.get("error")), draw_started_at=started,
            draw_finished_at=finished)
        self.current_draw["event_sequence"] = sequence
        self.latest_draw = self.copy(self.current_draw)
        self.record_timing("draw_callback", started, finished)

    def view_state(self, renderer):
        try:
            view = renderer._view
            return {"view_present": view is not None, "closed": getattr(view, "closed", None),
                    "dirty": getattr(view, "dirty", None), "needs_tick": getattr(view, "needs_tick", None),
                    "pending": getattr(getattr(view, "backend", None), "pending", None),
                    "next_update": getattr(renderer, "_next_update", None), **self.keys(renderer)}
        except ReferenceError as exc:
            return {"unavailable": str(exc)}

    def install(self, engine, bridge, viewport_state):
        """Observe the original functions once; never rerun eligibility policy."""
        def add(owner, name, replacement):
            guard = patch.object(owner, name, replacement)
            guard.start()
            self.run.guards.append(guard)

        original_update = engine.FSPTRenderEngine.view_update
        def update(renderer, context, graph):
            owned = not self.stopped and self.owns(context)
            with self.scope(renderer if owned else None):
                if owned:
                    self.remember(renderer)
                    return self.timed("view_update", original_update, renderer, context, graph)
                return original_update(renderer, context, graph)
        add(engine.FSPTRenderEngine, "view_update", update)

        original_request = engine.FSPTRenderEngine._request
        def request(renderer, context, scene):
            result = original_request(renderer, context, scene)
            self.safe("native_request", self.observe_request, renderer, context, scene, result)
            return result
        add(engine.FSPTRenderEngine, "_request", request)

        original_tick = viewport_state.tick
        def tick(view, *args, **kwargs):
            context = getattr(self.local, "pump", None)
            if context is not None and view is context["view"]:
                context["tick_called"] = True
                result = original_tick(view, *args, **kwargs)
                context["action"] = result
                return result
            return original_tick(view, *args, **kwargs)
        add(viewport_state, "tick", tick)

        for name in ("validate_publications", "validate_viewport_publications"):
            original_validator = getattr(bridge, name)
            def validate(*args, _name=name, _original=original_validator, **kwargs):
                context = getattr(self.local, "pump", None)
                failure, result = None, None
                try:
                    result = _original(*args, **kwargs)
                    return result
                except BaseException as exc:
                    failure = f"{type(exc).__name__}: {exc}"[:1024]
                    raise
                finally:
                    if context is not None:
                        stamps = args[1] if len(args) > 1 else kwargs.get("captured", ())
                        decision = {"boundary": _name, "eligible": failure is None,
                                    "reason": failure, "result": result,
                                    "sources": self.safe("eligibility_sources", self.sources, stamps)}
                        if len(context["decisions"]) < 8:
                            context["decisions"].append(decision)
                        else:
                            context["decision_drops"] += 1
            add(bridge, name, validate)

        original_pump = engine.FSPTRenderEngine._pump_view
        def pump(renderer):
            try:
                identity = self.identity(renderer)
                owned = (not self.stopped and getattr(renderer, "_location", None)
                         == tuple(identity[n] for n in ("window", "area", "region")))
            except (AttributeError, ReferenceError):
                owned = False
            previous = getattr(self.local, "pump", None)
            context = ({"view": renderer._view, "identity": identity, "tick_called": False,
                        "action": None, "decisions": [], "decision_drops": 0,
                        "before": self.view_state(renderer), "error": None} if owned else None)
            self.local.pump = context
            with self.scope(renderer if owned else None):
                started = self.clock() if owned else None
                try:
                    return original_pump(renderer)
                except BaseException as exc:
                    if context is not None:
                        context["error"] = f"{type(exc).__name__}: {exc}"[:1024]
                    raise
                finally:
                    if context is not None:
                        self.safe("pump", self.finish_pump, renderer, context, started, self.clock())
                    self.local.pump = previous
        add(engine.FSPTRenderEngine, "_pump_view", pump)

    def finish_pump(self, renderer, context, started, finished):
        rejected = [item["reason"] for item in context["decisions"] if item["reason"]]
        if context["error"]:
            rejected.append(context["error"])
        self.trace.record_pump(
            observed_at=finished, action=context["action"] or "no_tick", stage=self.run.stage,
            view_identity=context["identity"], request_identity=self.keys(renderer),
            eligibility={name: context[name] for name in ("tick_called", "decisions", "decision_drops", "before")}
                        | {"after": self.view_state(renderer)},
            rejection_reason="; ".join(rejected) or None, started_at=started, finished_at=finished)
        self.record_timing("pump_callback", started, finished)

    def binding(self):
        renderer = self.renderer() if self.renderer is not None else None
        if renderer is None or self.latest_draw is None:
            return None
        identity = self.identity(renderer)
        if getattr(renderer, "_location", None) != tuple(identity[n] for n in ("window", "area", "region")):
            return None
        info = dict(renderer._view_info)
        actual = self.copy({"state": self.state(info), "key": info.get("key"),
                            "samples": info.get("samples"), "source_identity": info.get("sources")})
        result = self.copy(self.latest_draw)
        result["metadata_matches_event"] = (identity == result["view_identity"]
                                            and all(result[name] == value for name, value in actual.items()))
        result["current_metadata"] = actual
        return result

    def capture_screen(self, path, *, expected=None):
        assert not getattr(self.run.callback, "drawing", False), "Screenshot capture ran inside draw"
        if self.capture_count >= 128:
            self.trace.mark_coverage_gap(reason="bounded screenshot count exhausted")
            return {"correlation": "MISSING", "reason": "bounded screenshot count exhausted"}
        self.capture_count += 1
        before = self.safe("screen_binding_before", self.binding)
        started = self.clock()
        receipt = {"path": str(path), "before": before, "after": None,
                   "capture_started_at": started, "correlation": "MISSING"}
        failure = None
        try:
            if path.exists():
                raise FileExistsError("Refusing to overwrite an original screen capture")
            with self.run.override():
                result = self.run.bpy.ops.screen.screenshot(filepath=str(path))
            if result != {"FINISHED"}:
                raise RuntimeError(f"Screenshot operator returned {result}")
        except Exception as exc:
            failure = f"{type(exc).__name__}: {exc}"[:1024]
        finished = self.clock()
        after = self.safe("screen_binding_after", self.binding)
        receipt.update(after=after, capture_finished_at=finished, duration_seconds=finished - started,
                       measurement_boundary="CPU screenshot operator bracket; no scan-out precision")
        self.record_timing("screen_capture", started, finished, {"error": failure})
        if failure:
            receipt.update(correlation="ERROR", reason=failure)
        elif before is None or after is None:
            receipt["reason"] = "missing owned draw event before or after capture"
        elif (before["event_sequence"] != after["event_sequence"]
              or not before["metadata_matches_event"] or not after["metadata_matches_event"]):
            receipt.update(correlation="RACE", reason="owned presentation changed during screen capture")
        elif expected is not None and (
                before["key"] != list(expected["telemetry"]["key"])
                or before["samples"] != expected["telemetry"]["samples"]):
            receipt["reason"] = "owned draw does not match the requested image observation"
        elif started - before["observed_at"] > 0.25:
            receipt["reason"] = "last owned callback is older than the observation coverage limit"
        else:
            receipt["correlation"] = "BRACKETED"
        metadata_started = self.clock()
        try:
            if failure is None:
                if not path.is_file() or path.stat().st_size == 0:
                    receipt.update(correlation="ERROR", reason="Screenshot output is missing or empty")
                else:
                    receipt.update(bytes=path.stat().st_size, sha256=self.run.base.sha(path))
        except Exception as exc:
            receipt.update(correlation="ERROR", reason=f"Screenshot output metadata failed: {exc}")
        finally:
            self.record_timing("screen_metadata", metadata_started, self.clock())
        if receipt["correlation"] != "BRACKETED":
            self.trace.mark_coverage_gap(reason=receipt.get("reason", "screen correlation missing"))
        self.captures.append(receipt)
        self.journal.enqueue("screen_capture", receipt)
        return self.copy(receipt)

    def screen_tick(self):
        if self.stopped or not self.screen_seconds or self.screen_status in {"COMPLETE", "INCOMPLETE"}:
            return
        now = self.clock()
        if self.screen_started is None:
            if self.run.stage not in {"live", "soak"}:
                return
            self.screen_started = self.screen_next = now
            self.screen_status = "RUNNING"
        if now - self.screen_started >= self.screen_seconds:
            self.screen_finished, self.screen_status = now, "COMPLETE"
            return
        if now < self.screen_next:
            return
        if self.capture_count >= 128:
            self.screen_finished, self.screen_status = now, "INCOMPLETE"
            self.trace.mark_coverage_gap(reason="bounded screenshot count exhausted")
            return
        self.screen_attempts += 1
        late = max(0.0, now - self.screen_next)
        self.screen_next = now + self.screen_interval
        receipt = self.capture_screen(self.run.folder / f"visibility-window-{self.screen_attempts:03d}.png")
        receipt["sampling_lateness_seconds"] = late
        self.captures[-1]["sampling_lateness_seconds"] = late

    def flush_journal(self, *, force=False):
        assert not getattr(self.run.callback, "drawing", False), "Journal IO ran inside draw"
        now = self.clock()
        if self.stopped or (not force and now < self.journal_next_flush):
            return self.journal.summary()
        self.journal_next_flush = now + 0.5
        return self.journal.flush()

    def annotate_draw(self, row, frame, draw_started):
        current = self.current_draw
        if (current is None or current["draw_started_at"] != draw_started
                or current["key"] != list(frame.key) or current["samples"] != frame.samples):
            row["visibility_context_status"] = "UNAVAILABLE"
            return
        row["visibility_context_status"] = "MATCHED_DRAW"
        row["native_request_context"] = self.copy(current["native_request_context"])
        row["observed_draw_finished_at"] = current["observed_at"]
        if "event_sequence" in current:
            row["visibility_event_sequence"] = current["event_sequence"]

    def install_report_writer(self, base):
        """Measure the existing writer without replacing its serialization policy."""
        observer, original_json, original_write = self, base.json, base.write_report
        class JsonProxy:
            def __getattr__(self, name):
                return getattr(original_json, name)
            def dumps(self, *args, **kwargs):
                return observer.timed("report_json_serialization", original_json.dumps, *args, **kwargs)
        def write(*args, **kwargs):
            return self.timed("report_write_callback", original_write, *args, **kwargs)
        for owner, name, replacement in ((base, "json", JsonProxy()), (base, "write_report", write)):
            guard = patch.object(owner, name, replacement)
            guard.start()
            self.run.guards.append(guard)

    def checkpoint(self):
        """Bounded scalar/tail report; raw histories never enter live checkpoints."""
        started = self.clock()
        last_screen = self.captures[-1] if self.captures else {}
        report = self.copy({
            "trace": self.trace.checkpoint(finished_at=self.stopped_at if self.stopped else started),
            "cpu_timing_scope": "host callback duration; nested scopes are not additive; not GPU performance",
            "report_timing_scope": "completed writes before this checkpoint; write callback includes JSON, IO and retries",
            "cpu_timings": self.timings, "cpu_event_count": self.timing_count,
            "cpu_events_dropped": self.timing_count - len(self.timing_events),
            "request_change_count": self.request_count,
            "request_changes_dropped": self.request_count - len(self.requests),
            "latest_request_change": self.requests[-1] if self.requests else None,
            "error_count": self.error_count, "latest_errors": list(self.errors)[-2:],
            "screens": {"requested_seconds": self.screen_seconds, "interval_seconds": self.screen_interval,
                        "started_at": self.screen_started, "finished_at": self.screen_finished,
                        "status": self.screen_status, "capture_count": self.capture_count,
                        "latest_capture": {name: last_screen[name] for name in
                            ("path", "sha256", "bytes", "correlation", "capture_started_at", "capture_finished_at")
                            if name in last_screen}},
            "raw_trace": self.raw_trace, "journal": self.journal.summary()})
        finished = self.clock()
        self.record_timing("visibility_checkpoint_snapshot", started, finished)
        report["checkpoint_snapshot_seconds"] = finished - started
        report["cpu_timings"]["visibility_checkpoint_snapshot"] = dict(self.timings["visibility_checkpoint_snapshot"])
        return report

    def finalize(self):
        """Stop observations, then durably persist the bounded raw history once."""
        if not self.stopped:
            self.stopped_at, self.stopped = self.clock(), True
            if self.screen_seconds and self.screen_status not in {"COMPLETE", "INCOMPLETE"}:
                self.screen_status, self.screen_finished = "INCOMPLETE", self.stopped_at
                self.trace.mark_coverage_gap(reason="requested screenshot window ended before complete coverage")
        self.journal.finish()
        if not self.raw_attempted:
            self.raw_attempted = True
            timings = {}
            try:
                started = self.clock()
                payload = self.snapshot()
                timings["snapshot_seconds"] = self.clock() - started
                started = self.clock()
                encoded = (json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")
                timings["serialization_seconds"] = self.clock() - started
                started = self.clock()
                digest = hashlib.sha256(encoded).hexdigest()
                timings["sha256_seconds"] = self.clock() - started
                started = self.clock()
                with self.raw_path.open("xb") as handle:
                    handle.write(encoded)
                    handle.flush()
                    os.fsync(handle.fileno())
                timings["write_seconds"] = self.clock() - started
                self.raw_trace = dict(status="WRITTEN", path=str(self.raw_path), sha256=digest,
                                      bytes=len(encoded), observations_stopped_at=self.stopped_at,
                                      write_scope="exclusive create, write, flush and fsync", **timings)
            except Exception as exc:
                self.raw_trace = dict(status="ERROR", path=str(self.raw_path),
                                      observations_stopped_at=self.stopped_at,
                                      error=f"{type(exc).__name__}: {exc}", **timings)
                self.error_count += 1
                self.errors.append({"operation": "raw_trace_persistence", "error": self.raw_trace["error"]})
        return self.checkpoint()

    def snapshot(self):
        """Full bounded history, used only after observation stops in production."""
        return self.copy({
            "observations_stopped_at": self.stopped_at,
            "raw_trace_timing_location": "main acceptance report: visibility.raw_trace",
            "journal": self.journal.summary(),
            "trace": self.trace.snapshot(finished_at=self.stopped_at if self.stopped else self.clock()),
            "cpu_timing_scope": "host callback duration; overlapping scopes are not additive; not GPU performance",
            "cpu_timings": self.timings, "cpu_events": list(self.timing_events),
            "cpu_event_count": self.timing_count, "cpu_events_dropped": self.timing_count - len(self.timing_events),
            "request_changes": list(self.requests), "request_change_count": self.request_count,
            "request_changes_dropped": self.request_count - len(self.requests),
            "error_count": self.error_count, "errors": list(self.errors),
            "screens": {"requested_seconds": self.screen_seconds, "interval_seconds": self.screen_interval,
                        "started_at": self.screen_started, "finished_at": self.screen_finished,
                        "status": self.screen_status, "maximum_capture_count": 128,
                        "capture_count": self.capture_count, "captures": list(self.captures)}})

class AsyncLiveAcceptance(reference.LiveAcceptance):
    def __init__(self, bpy, base, args):
        super().__init__(bpy, base, args)
        self.audits = OrderedDict()
        self.audit_count = 0
        self.audit_worker = GeometryAuditWorker(checked_geometry_audit) if getattr(args, "audit_worker", False) else None
        self.audit_worker_drops = 0
        self.guards = []
        self.callback = local()
        self.boundary_counts = Counter()
        self.soak_started = None
        self.soak_complete = False
        self.soak_last = None
        self.soak_last_draw = None
        self.soak_next_sample = 0
        self.visibility = (VisibilityObserver(
            self, max_events=getattr(args, "visibility_trace_events", 8192),
            screen_seconds=getattr(args, "visibility_screen_seconds", 0.0),
            screen_interval=getattr(args, "visibility_screen_interval", 0.5))
            if getattr(args, "visibility_trace", False) else None)

    def prepare(self):
        super().prepare()
        assert hasattr(self.engine, "viewport_observations"), "Asynchronous adapter is missing"
        self.report.update(verifier_sha256=self.base.sha(Path(__file__)),
                           reference_verifier_sha256=self.base.sha(REFERENCE),
                           requested_states=self.args.states,
                           requested_soak_seconds=self.args.soak_seconds,
                           proof_boundary="independent evaluated geometry at capture joined to completed draw",
                           performance_scope="instrumented functional proof; authoritative solver-ready age unmeasured")
        self.report["audit_mode"] = "bounded-worker-experiment" if self.audit_worker else "synchronous-reference"
        self.report["demo"]["authored_frame_end"] = int(self.scene.frame_end)
        # Extend only this private fixture's playback range to avoid an
        # unintended timeline rewind during the long ordinary-playback gate.
        self.scene.frame_end = max(self.scene.frame_end, self.args.states * 10,
                                   100000 if self.args.soak_seconds else 0)
        self.report["demo"]["acceptance_frame_end"] = int(self.scene.frame_end)
        adapter = importlib.import_module(self.addon.__name__ + ".blender.fspt_scene")
        original = adapter.extract_scene
        def capture(depsgraph, for_viewport=False):
            assert not getattr(self.callback, "drawing", False), "Drawing extracted scene geometry"
            observed = self.visibility is not None and self.visibility.active_owner
            snapshot = (self.visibility.timed("scene_capture", original, depsgraph, for_viewport=for_viewport)
                        if observed else original(depsgraph, for_viewport=for_viewport))
            if for_viewport and snapshot.publications:
                try:
                    if observed:
                        self.visibility.timed("independent_audit", self.audit_capture, depsgraph, snapshot)
                    else:
                        self.audit_capture(depsgraph, snapshot)
                except BaseException:
                    self.observer_error = traceback.format_exc()
                    raise
            return snapshot
        guard = patch.object(adapter, "extract_scene", capture)
        guard.start()
        self.guards.append(guard)
        backend = importlib.import_module(self.addon.__name__ + ".fspt.async_backend").AsyncCudaBackend
        for name in ("submit", "collect", "close"):
            original_method = getattr(backend, name)
            def checked(instance, *args, _name=name, _method=original_method, **kwargs):
                assert not getattr(self.callback, "drawing", False), f"Drawing called CUDA backend {_name}"
                if _name == "collect":
                    assert not kwargs.get("wait", False), "Ordinary live viewport waited for CUDA"
                self.boundary_counts[_name] += 1
                if self.visibility is not None and self.visibility.active_owner:
                    return self.visibility.timed("backend_" + _name, _method, instance, *args, **kwargs)
                return _method(instance, *args, **kwargs)
            guard = patch.object(backend, name, checked)
            guard.start()
            self.guards.append(guard)
        if self.visibility is not None:
            self.visibility.install(
                self.engine, importlib.import_module(self.addon.__name__ + ".blender.fspt_bridge"),
                importlib.import_module(self.addon.__name__ + ".fspt.viewport").ViewportState)
            self.visibility.install_report_writer(self.base)
            self.report["visibility_helper_sha256"] = self.base.sha(self.visibility.helper_path)
            self.refresh_visibility_report()
        self.base.checkpoint(self.path, self.report, "async_observer_ready")

    def audit_capture(self, depsgraph, snapshot):
        assert len(snapshot.publications) == 1
        stamp = snapshot.publications[0]
        assert stamp.channel == "EVALUATED_MESH" and stamp.source == "LIVE"
        scene = getattr(depsgraph.scene, "original", depsgraph.scene)
        assert self.surface.current_surface_publication(scene) == stamp
        session = self.bridge.session()
        assert session.owns_scene(scene) and session.surface_epoch == stamp.epoch
        surface = self.output.output_object(scene, self.output.SURFACE_NAME, ensure=False)
        if self.audit_worker is not None:
            self.collect_audits()
            if snapshot.digest in self.audits or snapshot.digest in self.audit_worker.jobs:
                return
            # Conservative reservation includes immutable owners and digest
            # gather/sort buffers. Do not read Blender arrays when saturated.
            reserved = audit_reservation(snapshot)
            if not self.audit_worker.available(reserved):
                self.audit_worker_drops += 1
                return
            points, faces = independent_arrays(depsgraph, surface, max_vertices=len(snapshot.vertices),
                                              max_faces=len(snapshot.triangles))
            assert len(faces) == stamp.triangle_count
            # Recheck after extraction; no Blender or solver owner reaches the worker.
            assert self.surface.current_surface_publication(scene) == stamp
            solver = session.solver
            metadata = {"captured_at_observer": time.monotonic(), "source_generation": stamp.generation,
                        "source_epoch": stamp.epoch, "source_scene": stamp.scene_token,
                        "solver_frame_at_capture": int(solver.frame),
                        "state_revision_at_capture": int(solver.liquid_state_revision)}
            assert self.audit_worker.submit(snapshot.digest, reserved, snapshot, points, faces, metadata)
            return
        geometry, vertices, triangles = reference._evaluated_geometry(depsgraph, surface)
        submitted, submitted_triangles = fluid_geometry(snapshot)
        assert geometry == submitted, "Captured FSPT fluid differs from independent evaluated mesh read"
        assert triangles == submitted_triangles == stamp.triangle_count
        solver = session.solver
        audit = {"snapshot_digest": snapshot.digest, "geometry_sha256": geometry,
                 "evaluated_vertex_count": vertices, "evaluated_triangle_count": triangles,
                 "captured_at_observer": time.monotonic(), "source_generation": stamp.generation,
                 "source_epoch": stamp.epoch, "source_scene": stamp.scene_token,
                 "solver_frame_at_capture": int(solver.frame),
                 "state_revision_at_capture": int(solver.liquid_state_revision)}
        if snapshot.digest in self.audits:
            assert self.audits[snapshot.digest]["geometry_sha256"] == geometry
        else:
            self.audits[snapshot.digest] = audit
            self.audit_count += 1
        while len(self.audits) > 64:
            self.audits.popitem(last=False)

    def collect_audits(self):
        if self.audit_worker is not None:
            completed = self.audit_worker.poll()
            self.audits.update(completed)
            self.audit_count += len(completed)
            while len(self.audits) > 64:
                self.audits.popitem(last=False)

    def observe_draw(self):
        original = self.engine.FSPTRenderEngine.view_draw
        def draw(renderer, context, depsgraph):
            before = self.engine._DRAW_COUNT
            draw_started = time.monotonic()
            self.callback.drawing = True
            try:
                original(renderer, context, depsgraph)
            finally:
                self.callback.drawing = False
            visibility = getattr(self, "visibility", None)
            draw_finished = time.monotonic() if visibility is not None else None
            if context.window != self.window or context.area != self.area or context.region != self.region:
                return
            if visibility is not None:
                visibility.safe("draw", visibility.observe_draw, renderer, context, draw_started, draw_finished)
            if (self.stage not in {"live", "pause_base", "refine", "freeze_base", "freeze",
                                  "reused_frame", "reopen", "soak"} or self.observer_error):
                return
            self.report["draw_observer"]["entered"] += 1
            try:
                info = dict(renderer._view_info)
                view = renderer._view
                if info.get("status") != "COMPLETE" or self.engine._DRAW_COUNT <= before or view is None:
                    self.drop("draw_not_complete", info.get("error", info.get("reason")))
                    return
                frame, snapshot = view.presentable, view.presented_snapshot
                if frame is None or snapshot is None or renderer._texture_frame is not frame:
                    self.drop("draw_missing_owned_frame")
                    return
                identity = self.stage, frame.key, frame.samples
                if identity == self.last_draw_identity:
                    return
                observation = (visibility.timed("draw_audit", self.capture_owned_draw,
                                                context, depsgraph, frame, snapshot, info, draw_started)
                               if visibility is not None else
                               self.capture_owned_draw(context, depsgraph, frame, snapshot, info, draw_started))
                if observation is not None:
                    self.last_draw_identity = identity
                    if len(self.pending) == self.pending.maxlen:
                        self.drop("observer_backlog")
                    self.pending.append(observation)
                    self.report["draw_observer"]["matched"] += 1
            except BaseException:
                self.observer_error = traceback.format_exc()
        return draw

    def capture_owned_draw(self, context, depsgraph, frame, snapshot, info, draw_started):
        if not frame.publications:
            self.drop("no_visible_publication")
            return None
        assert len(frame.publications) == 1 and snapshot.publications == frame.publications
        stamp = frame.publications[0]
        self.collect_audits()
        if self.audit_worker is not None and snapshot.digest not in self.audits:
            self.drop("independent_audit_pending_or_dropped")
            return None
        audit = join_geometry_audit(snapshot, self.audits)
        assert (audit["source_generation"], audit["source_epoch"], audit["source_scene"]) == (
            stamp.generation, stamp.epoch, stamp.scene_token)
        scene = getattr(depsgraph.scene, "original", depsgraph.scene)
        assert context.window.scene == scene and self.surface.id_token(scene) == stamp.scene_token
        bridge = importlib.import_module(self.addon.__name__ + ".blender.fspt_bridge")
        # Validate the independent start of the observed draw, rather than
        # moving its clock forward by this verifier's image/geometry hashing.
        presentation = bridge.validate_viewport_publications(
            scene, frame.publications, view_layer=depsgraph.view_layer,
            clock=lambda: draw_started)
        self.base.validate_info(info)
        assert info["backend"] == "warp-cuda-async-v1" and info["transport"] == "host-pinned-rgba32f"
        assert tuple(info["key"]) == frame.key and info["samples"] == frame.samples
        assert info["scene_frame"] == frame.scene_frame == snapshot.frame == stamp.timeline_frame
        sources = info.get("sources")
        assert sources and len(sources) == 1
        for name in ("scene_token", "owner_token", "epoch", "channel", "generation", "source",
                     "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision"):
            assert json.dumps(sources[0][name]) == json.dumps(getattr(stamp, name)), name
        pixels = np.array(frame.pixels, copy=True)
        assert pixels.ndim == 3 and pixels.shape[-1] == 4 and np.isfinite(pixels).all()
        row = {name: getattr(stamp, name) for name in (
            "timeline_frame", "source_timeline_frame", "solver_frame", "state_revision", "simulation_time", "epoch",
            "generation", "build_key", "channel", "source", "scene_token", "owner_token", "state_ready_at")}
        row.update(geometry_sha256=audit["geometry_sha256"], rendered_surface_sha256=audit["geometry_sha256"],
                   image_sha256=hashlib.sha256(pixels.tobytes()).hexdigest(),
                   evaluated_vertex_count=audit["evaluated_vertex_count"],
                   evaluated_triangle_count=audit["evaluated_triangle_count"], capture_audit=dict(audit),
                   presented_at_observer=draw_started, presentation_status=presentation["status"],
                   publication_to_draw_seconds=presentation["publication_age_seconds"],
                   solver_state_to_draw_seconds=presentation["solver_state_age_seconds"],
                   requested_frame_at_draw=int(scene.frame_current),
                   animation_playing=bool(context.window.screen.is_animation_playing), telemetry=info)
        visibility = getattr(self, "visibility", None)
        if visibility is not None:
            visibility.annotate_draw(row, frame, draw_started)
        if self.stage == "reopen":
            row["solver_particle_count"] = self.bridge.session().solver.particles.refresh_host_count()
        pixels.setflags(write=False)
        return row, pixels

    def observe(self, *, samples=1):
        while True:
            result = super().observe(samples=samples)
            if result is None:
                return None
            if self.stage in {"pause_base", "refine", "freeze_base", "reused_frame"} and (
                    result[0]["presentation_status"] != "CURRENT"
                    or result[0]["timeline_frame"] != self.scene.frame_current):
                self.drop("paused_control_requires_current_source")
                continue
            return result

    def refresh_visibility_report(self, *, ending=False):
        visibility = getattr(self, "visibility", None)
        if visibility is not None:
            snapshot = visibility.safe("report_snapshot",
                                       visibility.finalize if ending else visibility.checkpoint)
            if snapshot is not None:
                self.report["visibility"] = snapshot
            else:
                self.report["visibility_observer_errors"] = list(visibility.errors)

    def change_stage(self, stage):
        visibility = getattr(self, "visibility", None)
        if visibility is not None and stage != self.stage:
            visibility.safe("stage_change", visibility.trace.mark_coverage_gap,
                            reason=f"observation scope changed: {self.stage} to {stage}")
        return super().change_stage(stage)

    def save_observation(self, label, row, pixels, *, screenshot=False):
        visibility = getattr(self, "visibility", None)
        if visibility is None:
            return super().save_observation(label, row, pixels, screenshot=screenshot)
        super().save_observation(label, row, pixels, screenshot=False)
        if screenshot:
            path = self.folder / f"{label}-screenshot.png"
            receipt = visibility.safe("observation_screen", visibility.capture_screen, path, expected=row)
            row["screenshot_correlation"] = receipt
            if receipt is not None and "sha256" in receipt:
                row.update(screenshot=str(path), screenshot_sha256=receipt["sha256"])
            else:
                row["screenshot_not_saved"] = "Owned screenshot or correlation receipt was unavailable"

    def record_key_mismatch(self, prior, current, pixels):
        visibility = getattr(self, "visibility", None)
        if visibility is not None:
            def context():
                self.report["visibility_key_mismatch_context"] = visibility.copy({
                    "prior": prior.get("native_request_context"),
                    "rejected": current.get("native_request_context"),
                    "prior_draw_event": prior.get("visibility_event_sequence"),
                    "rejected_draw_event": current.get("visibility_event_sequence")})
            visibility.safe("key_context", context)
            self.refresh_visibility_report()
        return super().record_key_mismatch(prior, current, pixels)

    def fail(self):
        self.refresh_visibility_report(ending=True)
        return super().fail()

    def diagnostic(self):
        self.refresh_visibility_report()
        self.collect_audits()
        self.report["capture_audit_count"] = self.audit_count
        self.report["audit_worker_drops"] = self.audit_worker_drops
        if self.audit_worker is not None:
            self.report["audit_worker_reserved_bytes"] = self.audit_worker.reserved_bytes
        self.report["async_boundary_calls"] = dict(self.boundary_counts)
        super().diagnostic()

    def finish(self):
        if self.args.soak_seconds and not self.soak_complete:
            self.soak_started = self.soak_last_draw = time.monotonic()
            self.soak_next_sample = self.soak_started
            self.report["soak"] = {"status": "RUNNING", "new_states": 0, "changed_images": 0,
                                   "samples": [], "maximum_image_capacity": 0}
            self.scene.frame_end = max(self.scene.frame_end, 100000)
            self.change_stage("soak")
            self.play()
            return
        self.report["capture_audit_count"] = self.audit_count
        self.report["async_boundary_calls"] = dict(self.boundary_counts)
        if self.audit_worker is not None:
            self.audit_worker.close()
            self.collect_audits()
        self.refresh_visibility_report(ending=True)
        for guard in reversed(self.guards):
            guard.stop()
        self.draw_spy.stop()
        self.area.spaces.active.shading.type = "SOLID"
        self.scene.render.engine = "BLENDER_WORKBENCH"
        self.addon.unregister()
        scheduler = importlib.import_module(self.addon.__name__ + ".fspt.scheduler")
        arbiter = scheduler.get_arbiter(self.base.script_device())
        assert arbiter._active is None and not arbiter._viewport_waiters and not arbiter._final_waiters
        self.stage = "complete"
        self.report.update(status="VERIFIED", stage=self.stage,
                           elapsed_seconds=time.monotonic() - self.started)
        self.base.write_report(self.path, self.report)
        print("FSPT-ASYNC-LIVE-ACCEPTANCE-PASS", self.path, flush=True)
        self.bpy.ops.wm.quit_blender()

    def tick(self):
        visibility = getattr(self, "visibility", None)
        if visibility is not None:
            visibility.safe("screen_tick", visibility.screen_tick)
            visibility.safe("journal_flush", visibility.flush_journal)
        if self.stage != "soak":
            return super().tick()
        try:
            now = time.monotonic()
            if self.observer_error:
                raise RuntimeError(self.observer_error)
            assert now - self.started <= self.args.deadline, "Soak exceeded the owned deadline"
            assert self.scene.fluidsim.live and self.window.screen.is_animation_playing
            result = self.observe()
            if result is not None:
                row, pixels = result
                identity = row["epoch"], row["state_revision"]
                prior_identity = ((self.soak_last[0]["epoch"], self.soak_last[0]["state_revision"])
                                  if self.soak_last is not None else None)
                if identity != prior_identity:
                    if self.soak_last is not None:
                        prior, prior_pixels = self.soak_last
                        delta = verify_soak_advance(prior, row, prior_pixels, pixels,
                                                    record_key_mismatch=self.record_key_mismatch)
                        if row["geometry_sha256"] != prior["geometry_sha256"] and delta > 1e-6:
                            self.report["soak"]["changed_images"] += 1
                    self.soak_last = row, pixels
                    self.soak_last_draw = now
                    self.report["soak"]["new_states"] += 1
                    if now >= self.soak_next_sample:
                        self.save_observation(f"soak-{int(now - self.soak_started):03d}", row, pixels, screenshot=True)
                        self.report["soak"]["samples"].append(row)
                        self.soak_next_sample = now + 60
            assert now - self.soak_last_draw < 10, "Soak made no new completed live-image progress for 10 seconds"
            for renderer in tuple(self.engine._ENGINES):
                view = renderer._view
                if view is not None and view.backend is not None:
                    assert not view.error, view.error
                    capacity = view.backend._capacity
                    self.report["soak"]["maximum_image_capacity"] = max(
                        capacity, self.report["soak"]["maximum_image_capacity"])
            if now >= self.diagnostic_at:
                self.diagnostic_at = now + 1
                self.diagnostic()
            if now - self.soak_started >= self.args.soak_seconds:
                assert self.report["soak"]["new_states"] >= 2 and self.report["soak"]["changed_images"] > 0, (
                    "Soak did not produce independently changing fluid images")
                self.pause()
                self.soak_complete = True
                self.report["soak"].update(status="VERIFIED", elapsed_seconds=now - self.soak_started)
                self.finish()
                return None
            return 0.005
        except BaseException:
            self.fail()


def main():
    import bpy

    args = arguments()
    reference.LIVE_STATES = args.states
    run = AsyncLiveAcceptance(bpy, reference._fixture_helpers(), args)
    try:
        run.prepare()
        bpy.app.timers.register(run.tick, first_interval=0.05, persistent=True)
    except BaseException:
        run.fail()


if __name__ == "__main__":
    main()
