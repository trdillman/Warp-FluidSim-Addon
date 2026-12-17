"""G8 optics checks for the live water tracer (spec v2): Fresnel, Snell, total internal reflection."""

from __future__ import annotations

import math

import numpy as np
import pytest
import warp as wp

from fluidSim_warp_blender51.fspt_rt.optics import (
    absorption_sigma,
    beer_lambert,
    fresnel_dielectric,
    fresnel_reference,
    refract,
    snell_reference,
    water_interface,
)

WATER_IOR = 1.33


@wp.kernel
def _k_fresnel(theta: wp.array(dtype=float), eta: float, out: wp.array(dtype=float)):
    i = wp.tid()
    out[i] = fresnel_dielectric(wp.cos(theta[i]), eta)


@wp.kernel
def _k_refract(theta: wp.array(dtype=float), eta: float, out: wp.array(dtype=wp.vec4)):
    i = wp.tid()
    # surface normal +Z faces the incoming ray, which travels downward in the XZ plane
    d = wp.vec3(wp.sin(theta[i]), 0.0, -wp.cos(theta[i]))
    out[i] = refract(d, wp.vec3(0.0, 0.0, 1.0), eta)


@wp.kernel
def _k_beer(sigma: wp.vec3, dist: wp.array(dtype=float), out: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    out[i] = beer_lambert(sigma, dist[i])


@wp.kernel
def _k_water_interface(theta: wp.array(dtype=float), out: wp.array(dtype=wp.vec4)):
    i = wp.tid()
    d = wp.vec3(wp.sin(theta[i]), 0.0, -wp.cos(theta[i]))
    n = wp.vec3(0.0, 0.0, 1.0)
    ns = wp.normalize(wp.vec3(-0.022, 0.0, 1.0))
    _, td, f = water_interface(d, n, ns, 1.33)
    out[i] = wp.vec4(td[0], td[1], td[2], f)


@pytest.mark.parametrize("device", ["cpu", "cuda"])
def test_rough_water_transmits_only_across_geometric_surface(device):
    if device == "cuda" and not wp.is_cuda_available():
        pytest.skip("CUDA required")
    theta = wp.array(np.radians([50.0, 30.0]).astype(np.float32), dtype=float, device=device)
    out = wp.zeros(2, dtype=wp.vec4, device=device)
    wp.launch(_k_water_interface, dim=2, inputs=[theta, out], device=device)
    tir, transmitted = out.numpy()
    assert tir[3] == 1.0
    assert transmitted[2] < 0.0
    assert 0.0 < transmitted[3] < 1.0


def _angles(limit_deg: float, n: int = 181) -> np.ndarray:
    return np.radians(np.linspace(0.0, limit_deg, n)).astype(np.float32)


@pytest.mark.parametrize("n1,n2", [(1.0, WATER_IOR), (WATER_IOR, 1.0)])
def test_fresnel_matches_reference(cuda_device, n1, n2):
    theta = _angles(89.5)
    t = wp.array(theta, dtype=float, device=cuda_device)
    out = wp.zeros(len(theta), dtype=float, device=cuda_device)
    wp.launch(_k_fresnel, dim=len(theta), inputs=[t, n1 / n2, out], device=cuda_device)
    got = out.numpy()
    ref = np.array([fresnel_reference(float(a), n1, n2) for a in theta])
    assert np.max(np.abs(got - ref)) <= 0.01


def test_fresnel_normal_incidence(cuda_device):
    t = wp.array([0.0], dtype=float, device=cuda_device)
    out = wp.zeros(1, dtype=float, device=cuda_device)
    wp.launch(_k_fresnel, dim=1, inputs=[t, 1.0 / WATER_IOR, out], device=cuda_device)
    expected = ((WATER_IOR - 1.0) / (WATER_IOR + 1.0)) ** 2
    assert abs(float(out.numpy()[0]) - expected) < 1e-4
    assert abs(expected - 0.02006) < 1e-4


@pytest.mark.parametrize("n1,n2", [(1.0, WATER_IOR), (WATER_IOR, 1.0)])
def test_snell_angle(cuda_device, n1, n2):
    theta = _angles(89.0)
    t = wp.array(theta, dtype=float, device=cuda_device)
    out = wp.zeros(len(theta), dtype=wp.vec4, device=cuda_device)
    wp.launch(_k_refract, dim=len(theta), inputs=[t, n1 / n2, out], device=cuda_device)
    got = out.numpy()
    worst = 0.0
    for a, v in zip(theta, got):
        ref = snell_reference(float(a), n1, n2)
        if ref is None:
            assert v[3] < 0.5, f"refraction reported valid beyond the critical angle at {math.degrees(a):.2f} deg"
            continue
        assert v[3] > 0.5
        d = v[:3] / np.linalg.norm(v[:3])
        assert d[2] < 0.0, "refracted ray must continue through the surface"
        angle = math.acos(min(1.0, -float(d[2])))
        worst = max(worst, abs(math.degrees(angle - ref)))
    assert worst <= 0.5


def test_total_internal_reflection_is_complete(cuda_device):
    critical = math.degrees(math.asin(1.0 / WATER_IOR))
    theta = np.radians(np.linspace(critical + 0.05, 89.5, 100)).astype(np.float32)
    t = wp.array(theta, dtype=float, device=cuda_device)
    f = wp.zeros(len(theta), dtype=float, device=cuda_device)
    r = wp.zeros(len(theta), dtype=wp.vec4, device=cuda_device)
    wp.launch(_k_fresnel, dim=len(theta), inputs=[t, WATER_IOR, f], device=cuda_device)
    wp.launch(_k_refract, dim=len(theta), inputs=[t, WATER_IOR, r], device=cuda_device)
    assert np.all(f.numpy() == 1.0)
    assert np.all(r.numpy()[:, 3] == 0.0)


def test_beer_lambert(cuda_device):
    sigma = absorption_sigma((0.04, 0.24, 0.5), 1.0)
    dist = np.array([0.0, 0.25, 1.0, 2.0], dtype=np.float32)
    d = wp.array(dist, dtype=float, device=cuda_device)
    out = wp.zeros(len(dist), dtype=wp.vec3, device=cuda_device)
    wp.launch(_k_beer, dim=len(dist), inputs=[wp.vec3(*sigma), d, out], device=cuda_device)
    expected = np.exp(-np.outer(dist, sigma))
    assert np.allclose(out.numpy(), expected, rtol=0.02, atol=1e-6)
    # the absorption colour is what one unit of distance leaves
    assert np.allclose(out.numpy()[2], (0.04, 0.24, 0.5), rtol=0.02)
