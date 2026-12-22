"""Host driver for the M1 water tracer.

``WaterTracer`` owns the GPU buffers and runs one frame:

    trace (internal resolution, 1 sample) -> guided filter -> upscale +
    tonemap + 8-bit pack -> pinned readback

Inputs are bound separately so a live loop can swap the SDF state without
touching the static scene (M3 adds the renderer-owned slot and own stream).

No bpy imports allowed in this module.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
import warp as wp

from . import field as sdf_field
from .integrator import (
    Camera,
    Material,
    Settings,
    StaticScene,
    Water,
    trace_frame,
)
from .lights import EnvSpec, LightSpec, build_env, build_lights
from .optics import absorption_sigma
from .present import k_atrous, k_upscale_pack


@dataclass
class TracerSettings:
    internal_scale: float = 0.5     # spec: 50% per axis by default, 33% to 100%
    max_bounces: int = 8            # Live cap
    max_diffuse: int = 2
    split_depth: int = 2
    rr_start: int = 3
    max_steps: int = 256
    clamp: float = 10.0
    denoise_passes: int = 5
    exposure: float = 1.0


@dataclass
class WaterSpec:
    ior: float = 1.33
    absorption_colour: tuple = (0.04, 0.24, 0.5)
    absorption_distance: float = 1.0
    tint: tuple = (1.0, 1.0, 1.0)
    roughness: float = 0.0


@dataclass
class MaterialSpec:
    base: tuple = (0.8, 0.8, 0.8)
    emission: tuple = (0.0, 0.0, 0.0)
    roughness: float = 0.5
    metallic: float = 0.0
    transmission: float = 0.0
    ior: float = 1.45


@dataclass
class StaticMeshSpec:
    """World-space triangles of every static object, merged."""

    points: np.ndarray          # (N, 3) float32
    tris: np.ndarray            # (M, 3) int32
    tri_mat: np.ndarray         # (M,) int32
    corner_normals: np.ndarray  # (M * 3, 3) float32
    materials: list = field(default_factory=list)   # [MaterialSpec]


@dataclass
class CameraSpec:
    origin: tuple
    fwd: tuple
    up: tuple
    fov_x: float = math.radians(50.0)   # perspective, radians
    ortho_width: float = 0.0            # > 0 selects orthographic

    projection_aspect: float | None = None  # physical width / height

    @staticmethod
    def look_at(origin, target, fov_x, world_up=(0.0, 0.0, 1.0)):
        o = np.asarray(origin, dtype=np.float64)
        f = np.asarray(target, dtype=np.float64) - o
        f /= np.linalg.norm(f)
        r = np.cross(f, world_up)
        if np.linalg.norm(r) < 1e-8:
            r = np.cross(f, (0.0, 1.0, 0.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        return CameraSpec(tuple(o), tuple(f), tuple(u), fov_x)


def _v3(a) -> wp.vec3:
    return wp.vec3(float(a[0]), float(a[1]), float(a[2]))


def make_camera(spec: CameraSpec, width: int, height: int) -> Camera:
    f = np.asarray(spec.fwd, dtype=np.float64)
    f /= np.linalg.norm(f)
    u = np.asarray(spec.up, dtype=np.float64)
    r = np.cross(f, u)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    c = Camera()
    c.origin = _v3(spec.origin)
    c.fwd = _v3(f)
    c.right = _v3(r)
    c.up = _v3(u)
    aspect = 1.0 / (spec.projection_aspect or (float(width) / float(height)))
    if spec.ortho_width > 0.0:
        c.half_w = 0.5 * float(spec.ortho_width)
        c.ortho = 1
    else:
        c.half_w = math.tan(0.5 * float(spec.fov_x))
        c.ortho = 0
    c.half_h = c.half_w * aspect
    return c


class WaterTracer:
    """One renderer instance: GPU buffers plus bound scene, world and fluid state."""

    def __init__(self, device, out_width: int, out_height: int, settings: TracerSettings | None = None):
        self.device = wp.get_device(device)
        self.settings = settings or TracerSettings()
        self.out_w = int(out_width)
        self.out_h = int(out_height)
        s = max(0.33, min(1.0, float(self.settings.internal_scale)))
        self.w = max(8, int(round(self.out_w * s)))
        self.h = max(8, int(round(self.out_h * s)))
        dev = self.device
        shape = (self.h, self.w)
        self.color = wp.zeros(shape, dtype=wp.vec4, device=dev)
        self.albedo = wp.zeros(shape, dtype=wp.vec4, device=dev)
        self.normal_depth = wp.zeros(shape, dtype=wp.vec4, device=dev)
        self.flags = wp.zeros(shape, dtype=wp.int32, device=dev)
        self.ping = wp.zeros(shape, dtype=wp.vec4, device=dev)
        self.pong = wp.zeros(shape, dtype=wp.vec4, device=dev)
        self.out8 = wp.zeros(self.out_w * self.out_h, dtype=wp.uint32, device=dev)
        pinned = dev.is_cuda
        self.host8 = wp.empty(self.out_w * self.out_h, dtype=wp.uint32, device="cpu", pinned=pinned)
        self._readback_event = wp.Event(device=dev) if dev.is_cuda else None
        self._readback_pending = False
        self.grid = sdf_field.empty_grid(dev)
        self._sdf_keep = None
        self._skip = None
        self.static = self._empty_static()
        self.set_world(EnvSpec(), [])
        self.set_water(WaterSpec())
        self.frame_index = 0

    # -- binding ----------------------------------------------------------
    def _empty_static(self) -> StaticScene:
        sc = StaticScene()
        sc.mesh = wp.uint64(0)
        sc.has_mesh = 0
        sc.tri_mat = wp.zeros(1, dtype=wp.int32, device=self.device)
        sc.corner_normals = wp.zeros(3, dtype=wp.vec3, device=self.device)
        m = Material()
        m.base = wp.vec3(0.8, 0.8, 0.8)
        sc.materials = wp.array([m], dtype=Material, device=self.device)
        sc.eps = 1.0e-4
        self._mesh = None
        return sc

    def set_sdf(self, snapshot: "sdf_field.SdfSnapshot | None"):
        if snapshot is None:
            self.grid = sdf_field.empty_grid(self.device)
            return
        self.grid = snapshot.grid
        self._sdf_keep = snapshot

    def bind_render_sdf(self, surface_pipeline):
        snap = sdf_field.bind_render_sdf(surface_pipeline, self.device, skip=self._skip)
        self._skip = snap.grid.skip
        self.set_sdf(snap)
        return snap

    def set_static(self, spec: StaticMeshSpec | None):
        if spec is None or len(spec.tris) == 0:
            self.static = self._empty_static()
            return
        dev = self.device
        pts = wp.array(np.ascontiguousarray(spec.points, dtype=np.float32), dtype=wp.vec3, device=dev)
        idx = wp.array(np.ascontiguousarray(spec.tris, dtype=np.int32).ravel(), dtype=wp.int32, device=dev)
        mesh = wp.Mesh(points=pts, indices=idx)
        mats = []
        for m in (spec.materials or [MaterialSpec()]):
            mm = Material()
            mm.base = _v3(m.base)
            mm.emission = _v3(m.emission)
            mm.roughness = float(m.roughness)
            mm.metallic = float(m.metallic)
            mm.transmission = float(m.transmission)
            mm.ior = float(m.ior)
            mats.append(mm)
        sc = StaticScene()
        sc.mesh = mesh.id
        sc.has_mesh = 1
        sc.tri_mat = wp.array(np.clip(np.asarray(spec.tri_mat, dtype=np.int32), 0, len(mats) - 1),
                              dtype=wp.int32, device=dev)
        sc.corner_normals = wp.array(np.ascontiguousarray(spec.corner_normals, dtype=np.float32),
                                     dtype=wp.vec3, device=dev)
        sc.materials = wp.array(mats, dtype=Material, device=dev)
        ext = float(np.linalg.norm(np.ptp(np.asarray(spec.points), axis=0))) if len(spec.points) else 1.0
        sc.eps = max(1.0e-5, 1.0e-5 * ext)
        self._mesh, self.static = mesh, sc
        self._static_points = pts
        self._static_idx = idx
        self.scene_radius = 0.5 * ext

    def set_world(self, env: EnvSpec, lamps: list[LightSpec], scene_radius: float | None = None):
        r = float(scene_radius if scene_radius is not None else getattr(self, "scene_radius", 5.0))
        self.lights, self.num_lights, p_env = build_lights(lamps, env, r, self.device)
        self.env = build_env(env, self.device, select_prob=p_env)

    def set_water(self, spec: WaterSpec):
        w = Water()
        w.ior = float(spec.ior)
        w.sigma = _v3(absorption_sigma(spec.absorption_colour, spec.absorption_distance))
        w.tint = _v3(spec.tint)
        w.roughness = float(min(max(spec.roughness, 0.0), 0.1))
        self.water = w

    # -- frame ------------------------------------------------------------
    def _settings(self) -> Settings:
        s = self.settings
        st = Settings()
        st.max_bounces = int(s.max_bounces)
        st.max_diffuse = int(s.max_diffuse)
        st.split_depth = int(s.split_depth)
        st.rr_start = int(s.rr_start)
        st.max_steps = int(s.max_steps)
        st.frame = int(self.frame_index)
        st.clamp = float(s.clamp)
        st.num_lights = int(self.num_lights)
        return st

    def trace(self, camera: CameraSpec, stream=None):
        cam = make_camera(camera, self.w, self.h)
        wp.launch(trace_frame, dim=(self.h, self.w), inputs=[
            self.grid, self.static, self.env, self.lights, self.water, cam, self._settings(),
            self.w, self.h, self.color, self.albedo, self.normal_depth, self.flags],
            device=self.device, stream=stream)
        self.frame_index += 1

    def filter(self, stream=None):
        src = self.color
        bufs = (self.ping, self.pong)
        for i in range(int(self.settings.denoise_passes)):
            dst = bufs[i % 2]
            wp.launch(k_atrous, dim=(self.h, self.w),
                      inputs=[src, self.normal_depth, self.flags, 1 << i, self.w, self.h, dst],
                      device=self.device, stream=stream)
            src = dst
        return src

    def pack(self, src, stream=None):
        wp.launch(k_upscale_pack, dim=(self.out_h, self.out_w),
                  inputs=[src, self.w, self.h, self.out_w, self.out_h, float(self.settings.exposure), self.out8],
                  device=self.device, stream=stream)

    def readback(self, stream=None):
        if self._readback_event is not None:
            stream = stream if stream is not None else wp.get_stream(self.device)
            if self._readback_pending:
                stream.wait_event(self._readback_event)
        wp.copy(self.host8, self.out8, stream=stream)
        if self._readback_event is not None:
            stream.record_event(self._readback_event)
            self._readback_pending = True

    def render(self, camera: CameraSpec, stream=None, readback: bool = True):
        self.trace(camera, stream)
        src = self.filter(stream)
        self.pack(src, stream)
        if readback:
            self.readback(stream)
        return src

    def timed_render(self, camera: CameraSpec) -> dict:
        """Run one frame with a sync after each stage; returns stage times in ms."""
        dev = self.device
        t = {}
        wp.synchronize_device(dev)
        t0 = time.perf_counter()
        self.trace(camera)
        wp.synchronize_device(dev)
        t1 = time.perf_counter()
        src = self.filter()
        wp.synchronize_device(dev)
        t2 = time.perf_counter()
        self.pack(src)
        wp.synchronize_device(dev)
        t3 = time.perf_counter()
        self.readback()
        wp.synchronize_device(dev)
        t4 = time.perf_counter()
        t["trace"] = (t1 - t0) * 1e3
        t["filter"] = (t2 - t1) * 1e3
        t["pack"] = (t3 - t2) * 1e3
        t["readback"] = (t4 - t3) * 1e3
        t["total"] = (t4 - t0) * 1e3
        return t

    def rgba8(self) -> np.ndarray:
        """Last read-back image as (H, W, 4) uint8, row 0 at the bottom."""
        if self._readback_pending:
            wp.synchronize_event(self._readback_event)
            self._readback_pending = False
        return self.host8.numpy().view(np.uint8).reshape(self.out_h, self.out_w, 4)

    def linear(self) -> np.ndarray:
        """Unfiltered linear radiance at internal resolution, row 0 at the top."""
        return self.color.numpy()
