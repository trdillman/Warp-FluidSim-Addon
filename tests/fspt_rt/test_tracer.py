"""Correctness checks for the live water tracer (spec v2 M1): SDF hits and normals,
empty-space skipping, world light sampling, and whole-frame light transport
(total internal reflection and Beer-Lambert through a water slab)."""

from __future__ import annotations

import math

import numpy as np
import pytest
import warp as wp

from fluidSim_warp_blender51.fspt_rt import field as F
from fluidSim_warp_blender51.fspt_rt.integrator import Settings, StaticScene, Water, shadow, specular_lamps
from fluidSim_warp_blender51.fspt_rt.lights import (
    LIGHT_RECT, Env, EnvSpec, Light, LightSpec, build_env, build_lights, env_eval,
    env_pdf, env_power_estimate, env_sample,
)
from fluidSim_warp_blender51.fspt_rt.optics import absorption_sigma, fresnel_reference
from fluidSim_warp_blender51.fspt_rt.tracer import CameraSpec, TracerSettings, WaterSpec, WaterTracer

H = 0.05


def _sphere_snapshot(device, radius=0.6):
    fn = lambda p: np.linalg.norm(p, axis=1) - radius  # noqa: E731
    return F.build_sparse_from_function(fn, (-1.6, -1.6, -1.6), H, (64, 64, 64), 4 * H, device)


@wp.kernel
def _k_march(g: F.SdfGrid, o: wp.array(dtype=wp.vec3), d: wp.array(dtype=wp.vec3),
             t_out: wp.array(dtype=wp.vec3), n_out: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    r = F.march_sdf(g, o[i], d[i], 0.0, 1.0e30, 512)
    t_out[i] = r
    p = o[i] + d[i] * r[0]
    n_out[i] = F.sdf_normal(g, p, d[i])


def _rays(n, rng, radius=3.0, aim=0.5):
    o = rng.normal(size=(n, 3))
    o = o / np.linalg.norm(o, axis=1, keepdims=True) * radius
    tgt = rng.uniform(-aim, aim, size=(n, 3))
    d = tgt - o
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return o.astype(np.float32), d.astype(np.float32)


def _march(device, snap, o, d):
    n = len(o)
    t = wp.zeros(n, dtype=wp.vec3, device=device)
    nn = wp.zeros(n, dtype=wp.vec3, device=device)
    wp.launch(_k_march, dim=n, inputs=[snap.grid, wp.array(o, dtype=wp.vec3, device=device),
                                       wp.array(d, dtype=wp.vec3, device=device), t, nn], device=device)
    return t.numpy(), nn.numpy()


def test_sphere_hit_distance_and_normal(cuda_device):
    radius = 0.6
    snap = _sphere_snapshot(cuda_device, radius)
    rng = np.random.default_rng(3)
    o, d = _rays(4000, rng)
    res, nrm = _march(cuda_device, snap, o, d)
    # analytic intersection
    b = np.sum(o * d, axis=1)
    c = np.sum(o * o, axis=1) - radius * radius
    disc = b * b - c
    hit_ref = disc > 0.0
    t_ref = -b - np.sqrt(np.maximum(disc, 0.0))
    hit = res[:, 1] > 0.5
    # grazing rays within a voxel of the silhouette may go either way
    p_close = o + d * (-b)[:, None]
    miss_dist = np.linalg.norm(p_close, axis=1) - radius
    clear = np.abs(miss_dist) > H
    assert np.array_equal(hit[clear], hit_ref[clear])
    both = hit & hit_ref & clear
    assert both.sum() > 1000
    err = np.abs(res[both, 0] - t_ref[both])
    assert np.percentile(err, 99) < 0.1 * H
    p = o[both] + d[both] * res[both, 0][:, None]
    n_ref = p / np.linalg.norm(p, axis=1, keepdims=True)
    cosang = np.clip(np.sum(nrm[both] * n_ref, axis=1), -1.0, 1.0)
    ang = np.degrees(np.arccos(cosang))
    assert np.percentile(ang, 99) < 2.0


def test_empty_space_skip_changes_nothing(cuda_device):
    snap = _sphere_snapshot(cuda_device)
    rng = np.random.default_rng(11)
    o, d = _rays(4000, rng, aim=0.9)
    with_skip, _ = _march(cuda_device, snap, o, d)
    g = snap.grid
    g_off = F.SdfGrid()
    for name in ("data", "table", "vdim", "ldim", "origin", "h", "scale", "outside", "lo", "hi", "enabled"):
        setattr(g_off, name, getattr(g, name))
    g_off.skip = wp.zeros(g.skip.shape[0], dtype=wp.uint8, device=cuda_device)
    snap_off = F.SdfSnapshot(grid=g_off, active_leaves=snap.active_leaves, voxel_size=snap.voxel_size,
                             bounds_lo=snap.bounds_lo, bounds_hi=snap.bounds_hi)
    no_skip, _ = _march(cuda_device, snap_off, o, d)
    # rays that only graze the surface (within a voxel) depend on where steps land
    b = np.sum(o * d, axis=1)
    miss_dist = np.linalg.norm(o - d * b[:, None], axis=1) - 0.6
    clear = np.abs(miss_dist) > H
    assert np.array_equal(with_skip[clear, 1] > 0.5, no_skip[clear, 1] > 0.5)
    both = (with_skip[:, 1] > 0.5) & (no_skip[:, 1] > 0.5)
    assert np.max(np.abs(with_skip[both, 0] - no_skip[both, 0])) < 0.1 * H
    # skipping must actually save work on rays that miss


def _no_skip(snap, device):
    g = snap.grid
    g_off = F.SdfGrid()
    for name in ("data", "table", "vdim", "ldim", "origin", "h", "scale", "outside", "lo", "hi", "enabled"):
        setattr(g_off, name, getattr(g, name))
    g_off.skip = wp.zeros(g.skip.shape[0], dtype=wp.uint8, device=device)
    return F.SdfSnapshot(grid=g_off, active_leaves=snap.active_leaves, voxel_size=snap.voxel_size,
                         bounds_lo=snap.bounds_lo, bounds_hi=snap.bounds_hi)


def test_empty_space_skip_saves_steps_over_open_air(cuda_device):
    # a low pool and a drop high above it: the box between them is open air
    def fn(p):
        drop = np.linalg.norm(p - np.array([2.0, 0.0, 1.0]), axis=1) - 0.3
        return np.minimum(p[:, 2] + 1.0, drop)
    snap = F.build_sparse_from_function(fn, (-3.2, -3.2, -1.6), H, (128, 128, 64), 4 * H, cuda_device)
    rng = np.random.default_rng(2)
    n = 2000
    o = np.stack([rng.uniform(-3.0, -2.0, n), rng.uniform(-2.0, 2.0, n), np.full(n, 1.2)], 1).astype(np.float32)
    d = np.stack([np.ones(n), rng.uniform(-0.2, 0.2, n), rng.uniform(-1.0, -0.8, n)], 1)
    d = (d / np.linalg.norm(d, axis=1, keepdims=True)).astype(np.float32)
    a, _ = _march(cuda_device, snap, o, d)
    b, _ = _march(cuda_device, _no_skip(snap, cuda_device), o, d)
    assert np.array_equal(a[:, 1] > 0.5, b[:, 1] > 0.5)
    assert np.all(a[:, 1] > 0.5)
    assert np.max(np.abs(a[:, 0] - b[:, 0])) < 0.1 * H
    assert a[:, 2].mean() < 0.75 * b[:, 2].mean()


def _test_image(h=64, w=128):
    rng = np.random.default_rng(5)
    img = rng.uniform(0.0, 1.0, size=(h, w, 3)).astype(np.float32)
    img[h // 2:h // 2 + 6, 20:30] = 50.0   # a bright patch
    return img


@wp.kernel
def _k_env_pdf_grid(env: Env, n_theta: int, n_phi: int, out: wp.array(dtype=float)):
    i, j = wp.tid()
    th = (float(i) + 0.5) * wp.pi / float(n_theta)
    ph = (float(j) + 0.5) * 2.0 * wp.pi / float(n_phi)
    d = wp.vec3(wp.sin(th) * wp.cos(ph), wp.sin(th) * wp.sin(ph), wp.cos(th))
    out[i * n_phi + j] = env_pdf(env, d) * wp.sin(th)


@wp.kernel
def _k_env_sample(env: Env, seed: int, out: wp.array(dtype=wp.vec4), pdf_again: wp.array(dtype=float),
                  radiance: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    rng = wp.rand_init(seed, i)
    s = env_sample(env, wp.randf(rng), wp.randf(rng))
    out[i] = s
    d = wp.vec3(s[0], s[1], s[2])
    pdf_again[i] = env_pdf(env, d)
    radiance[i] = env_eval(env, d)


def test_env_pdf_integrates_to_one(cuda_device):
    env = build_env(EnvSpec(image=_test_image(), strength=1.0), cuda_device)
    nt, nphi = 256, 512
    out = wp.zeros(nt * nphi, dtype=float, device=cuda_device)
    wp.launch(_k_env_pdf_grid, dim=(nt, nphi), inputs=[env, nt, nphi, out], device=cuda_device)
    integral = float(out.numpy().sum()) * (math.pi / nt) * (2.0 * math.pi / nphi)
    assert abs(integral - 1.0) < 0.02


def test_env_sampling_is_unbiased(cuda_device):
    """Sampling the world by its own pdf must reproduce the world's mean radiance."""
    img = _test_image()
    env = build_env(EnvSpec(image=img, strength=1.0), cuda_device)
    n = 200_000
    s = wp.zeros(n, dtype=wp.vec4, device=cuda_device)
    pdf2 = wp.zeros(n, dtype=float, device=cuda_device)
    rad = wp.zeros(n, dtype=wp.vec3, device=cuda_device)
    wp.launch(_k_env_sample, dim=n, inputs=[env, 7, s, pdf2, rad], device=cuda_device)
    sv = s.numpy()
    assert np.allclose(np.linalg.norm(sv[:, :3], axis=1), 1.0, atol=1e-4)
    assert np.allclose(sv[:, 3], pdf2.numpy(), rtol=1e-3, atol=1e-6)
    # estimate of the integral of radiance over the sphere
    lum = rad.numpy() @ np.array([0.2126, 0.7152, 0.0722])
    est = float(np.mean(lum / np.maximum(sv[:, 3], 1e-12)))
    # reference by uniform quadrature with the same lookup
    nt, nphi = 256, 512
    th = (np.arange(nt) + 0.5) * math.pi / nt
    ph = (np.arange(nphi) + 0.5) * 2.0 * math.pi / nphi
    tt, pp = np.meshgrid(th, ph, indexing="ij")
    dirs = np.stack([np.sin(tt) * np.cos(pp), np.sin(tt) * np.sin(pp), np.cos(tt)], -1).reshape(-1, 3)
    rr = wp.zeros(len(dirs), dtype=wp.vec3, device=cuda_device)
    _eval_dirs(cuda_device, env, dirs, rr)
    ref = float((rr.numpy() @ np.array([0.2126, 0.7152, 0.0722]) * np.sin(tt).ravel()).sum()
                * (math.pi / nt) * (2.0 * math.pi / nphi))
    assert abs(est - ref) / ref < 0.02


@wp.kernel
def _k_env_eval(env: Env, d: wp.array(dtype=wp.vec3), out: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    out[i] = env_eval(env, d[i])


def _eval_dirs(device, env, dirs, out):
    wp.launch(_k_env_eval, dim=len(dirs), inputs=[env, wp.array(dirs.astype(np.float32), dtype=wp.vec3, device=device), out],
              device=device)


def _hemisphere_env(bright_down: bool, h=32, w=64):
    img = np.zeros((h, w, 3), dtype=np.float32)
    # rows are stored bottom-up: row 0 looks straight down
    if bright_down:
        img[: h // 2] = 1.0
    else:
        img[h // 2:] = 1.0
    return EnvSpec(image=img, strength=1.0)


def _tracer(device, snap, env, water, size=8):
    t = WaterTracer(device, size, size, TracerSettings(internal_scale=1.0, denoise_passes=0))
    t.set_sdf(snap)
    t.set_world(env, [], scene_radius=3.0)
    t.set_water(water)
    return t


def _mean_radiance(tracer, cam, frames=4):
    acc = np.zeros(3)
    for _ in range(frames):
        tracer.trace(cam)
        acc += tracer.linear()[..., :3].reshape(-1, 3).mean(axis=0)
    return acc / frames


def _slab(device, top=0.0, bottom=None):
    if bottom is None:
        fn = lambda p: p[:, 2] - top  # noqa: E731
    else:
        fn = lambda p: np.maximum(p[:, 2] - top, bottom - p[:, 2])  # noqa: E731
    return F.build_sparse_from_function(fn, (-3.2, -3.2, -1.6), H, (128, 128, 64), 4 * H, device)


@wp.kernel
def _k_segment_regressions(g: F.SdfGrid, out: wp.array(dtype=wp.vec3)):
    out[0] = F.march_sdf(g, wp.vec3(0.0, 0.0, 0.04), wp.vec3(0.0, 0.0, -1.0), 0.0, 0.042, 64)
    span = F.ray_box(wp.vec3(0.0, 0.0, 0.0), wp.vec3(0.0, 0.0, 1.0),
                     wp.vec3(0.0, -1.0, -1.0), wp.vec3(1.0, 1.0, 1.0))
    out[1] = wp.vec3(span[0], span[1], 0.0)


def test_march_checks_short_endpoint_and_parallel_boundary():
    g = _slab("cpu").grid
    out = wp.zeros(2, dtype=wp.vec3, device="cpu")
    wp.launch(_k_segment_regressions, dim=1, inputs=[g, out], device="cpu")
    crossing, span = out.numpy()
    assert crossing[:2] == pytest.approx([0.04, 1.0], abs=1e-5)
    assert span[:2] == pytest.approx([0.0, 1.0])


@wp.kernel
def _k_distant_march(g: F.SdfGrid, h: float, out: wp.array(dtype=wp.vec3)):
    origin = wp.vec3(4.0 * h, 4.0 * h, 1024.0)
    direction = wp.vec3(0.0, 0.0, -1.0)
    out[0] = F.march_sdf(g, origin, direction, 0.0, 1024.0, 64)
    out[1] = F.march_sdf(g, origin, direction, 0.0, 1024.0 - 9.0 * h, 64)


def test_distant_march_progresses_past_empty_leaf_at_float32_precision():
    h = 1.0 / 1024.0
    field = F.build_sparse_from_function(
        lambda points: np.clip(points[:, 2] - 8 * h, -4 * h, 4 * h),
        (0.0, 0.0, 0.0), h, (8, 8, 64), 4 * h, "cpu",
    )
    assert field.active_leaves == 8
    out = wp.zeros(2, dtype=wp.vec3, device="cpu")
    wp.launch(_k_distant_march, dim=1, inputs=[field.grid, h, out], device="cpu")
    crossing, bounded = out.numpy()
    assert crossing[:2] == pytest.approx([1024.0 - 8.0 * h, 1.0], abs=1e-5, rel=0.0)
    assert bounded[:2] == pytest.approx([1024.0 - 9.0 * h, 0.0], abs=1e-5, rel=0.0)


@wp.kernel
def _k_finite_shadow(g: F.SdfGrid, sc: StaticScene, st: Settings, w: Water, out: wp.array(dtype=wp.vec3)):
    out[0] = shadow(g, sc, st, w, wp.vec3(0.0, 0.0, -0.2), wp.vec3(1.0, 0.0, 0.0), 0.1, 1)


def test_finite_underwater_shadow_absorbs_once():
    tracer = _tracer("cpu", _slab("cpu"), EnvSpec(), WaterSpec(absorption_colour=(0.1, 0.2, 0.3)))
    out = wp.zeros(1, dtype=wp.vec3, device="cpu")
    wp.launch(_k_finite_shadow, dim=1, inputs=[tracer.grid, tracer.static, tracer._settings(), tracer.water, out],
              device="cpu")
    assert out.numpy()[0] == pytest.approx(np.power([0.1, 0.2, 0.3], 0.1))


def test_world_power_and_radiance_agree_on_invalid_pixels():
    spec = EnvSpec(image=np.array([[[np.inf, np.nan, -1.0], [2.0, 3.0, 4.0]]], dtype=np.float32))
    env = build_env(spec, "cpu")
    clean = env.image.numpy()
    assert clean.tolist() == [[[0.0, 0.0, 0.0], [2.0, 3.0, 4.0]]]
    assert env_power_estimate(spec) == pytest.approx(env_power_estimate(EnvSpec(image=clean)))


def _ortho(origin, direction, width=0.02):
    d = np.asarray(direction, dtype=np.float64)
    d /= np.linalg.norm(d)
    up = np.cross(np.cross(d, (0.0, 1.0, 0.0)), d)
    if np.linalg.norm(up) < 1e-6:
        up = np.array((0.0, 1.0, 0.0))
    return CameraSpec(origin=tuple(origin), fwd=tuple(d), up=tuple(up / np.linalg.norm(up)), ortho_width=width)


def test_total_internal_reflection_leaks_nothing(cuda_device):
    """Looking up from inside the water beyond the critical angle sees only the dark floor of the sky."""
    snap = _slab(cuda_device)
    env = _hemisphere_env(bright_down=False)
    water = WaterSpec(absorption_colour=(1.0, 1.0, 1.0))
    t = _tracer(cuda_device, snap, env, water)
    theta = math.radians(60.0)   # beyond 48.75 degrees
    cam = _ortho((-2.5, 0.0, -0.5), (math.sin(theta), 0.0, math.cos(theta)))
    assert np.all(_mean_radiance(t, cam) == 0.0)
    # below the critical angle the sky is seen through the surface
    theta = math.radians(30.0)
    cam = _ortho((-2.5, 0.0, -0.5), (math.sin(theta), 0.0, math.cos(theta)))
    seen = _mean_radiance(t, cam)
    expected = 1.0 - fresnel_reference(theta, 1.33, 1.0)
    assert np.allclose(seen, expected, rtol=0.02)


@pytest.mark.parametrize("thickness", [H, 0.5])
def test_beer_lambert_through_water_slab(cuda_device, thickness):
    snap = _slab(cuda_device, top=0.0, bottom=-thickness)
    env = _hemisphere_env(bright_down=True)
    colour = (0.04, 0.24, 0.5)
    water = WaterSpec(absorption_colour=colour, absorption_distance=1.0)
    t = _tracer(cuda_device, snap, env, water)
    cam = _ortho((0.0, 0.0, 1.0), (0.0, 0.0, -1.0))
    seen = _mean_radiance(t, cam)
    f0 = fresnel_reference(0.0, 1.0, 1.33)
    sigma = absorption_sigma(colour, 1.0)
    expected = (1.0 - f0) ** 2 * np.exp(-sigma * thickness)
    assert np.allclose(seen, expected, rtol=0.02), (seen, expected)


def test_translated_thin_slab_does_not_rehit_its_entry_interface():
    h = 1.0 / 1024.0
    top = 100.03125
    thickness = 10 * h
    snap = F.build_sparse_from_function(
        lambda p: np.maximum(p[:, 2] - top, top - thickness - p[:, 2]),
        (-32 * h, -32 * h, top - 24 * h), h, (64, 64, 40), 4 * h, "cpu",
    )
    colour = (0.04, 0.24, 0.5)
    tracer = _tracer("cpu", snap, _hemisphere_env(bright_down=True),
                     WaterSpec(absorption_colour=colour, absorption_distance=thickness))
    cam = _ortho((0.0, 0.0, top + 0.1), (0.0, 0.0, -1.0), width=0.01)
    seen = _mean_radiance(tracer, cam)
    f0 = fresnel_reference(0.0, 1.0, 1.33)
    assert seen == pytest.approx(np.asarray(colour) * (1.0 - f0) ** 2, rel=0.03)


@wp.kernel
def _k_area_lamp_attenuation(lights: wp.array(dtype=Light), out: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    tmax = float(i + 2)
    out[i] = specular_lamps(lights, 1, wp.vec3(0.0), wp.vec3(0.0, 0.0, 1.0),
                            tmax, tmax, wp.vec3(1.0), 1)


def test_underwater_area_lamp_attenuates_to_its_own_distance():
    spec = LightSpec(kind=LIGHT_RECT, pos=(0, 0, 1), normal=(0, 0, -1),
                     axis_u=(0.5, 0, 0), axis_v=(0, 0.5, 0), strength=math.pi)
    lights, _, _ = build_lights([spec], None, 3.0, "cpu")
    out = wp.zeros(2, dtype=wp.vec3, device="cpu")
    wp.launch(_k_area_lamp_attenuation, dim=2, inputs=[lights, out], device="cpu")
    assert np.allclose(out.numpy(), math.exp(-1.0))
