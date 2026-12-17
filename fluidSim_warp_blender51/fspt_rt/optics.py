"""Optics building blocks shared by the integrator and the G8 sanity tests.

Every GPU function has a NumPy twin with the same formula written
independently from the exact Fresnel equations, so tests can check one
against the other and against textbook values.

No bpy imports allowed in this module.
"""

from __future__ import annotations

import math

import numpy as np
import warp as wp

wp.set_module_options({"enable_backward": False})


@wp.func
def reflect(d: wp.vec3, n: wp.vec3) -> wp.vec3:
    """Mirror ``d`` about ``n`` (``n`` unit length, either side)."""
    return d - n * (2.0 * wp.dot(d, n))


@wp.func
def refract(d: wp.vec3, n: wp.vec3, eta: float) -> wp.vec4:
    """Snell refraction of unit ``d`` through a surface with unit normal ``n``.

    ``n`` must face against ``d`` (dot(n, d) <= 0). ``eta`` is n_incident /
    n_transmitted. Returns (dir, 1) or (0, 0, 0, 0) on total internal reflection.
    """
    cosi = -wp.dot(n, d)
    k = 1.0 - eta * eta * (1.0 - cosi * cosi)
    if k < 0.0:
        return wp.vec4(0.0, 0.0, 0.0, 0.0)
    t = wp.normalize(d * eta + n * (eta * cosi - wp.sqrt(k)))
    return wp.vec4(t[0], t[1], t[2], 1.0)


@wp.func
def fresnel_dielectric(cosi: float, eta: float) -> float:
    """Unpolarised Fresnel reflectance for a dielectric interface.

    ``cosi`` is the cosine between the incoming ray and the facing normal
    (0..1), ``eta`` is n_incident / n_transmitted. Returns 1 on total internal
    reflection.
    """
    c = wp.clamp(cosi, 0.0, 1.0)
    sin2t = eta * eta * (1.0 - c * c)
    if sin2t >= 1.0:
        return 1.0
    cost = wp.sqrt(1.0 - sin2t)
    rs = (eta * c - cost) / (eta * c + cost)
    rp = (c - eta * cost) / (c + eta * cost)
    return 0.5 * (rs * rs + rp * rp)


@wp.func
def water_interface(d: wp.vec3, n: wp.vec3, ns: wp.vec3, eta: float):
    """Scatter against the rough normal only when transmission crosses the interface."""
    if wp.dot(ns, d) > 0.0:
        ns = n
    tr = refract(d, ns, eta)
    td = wp.vec3(tr[0], tr[1], tr[2])
    if tr[3] > 0.5 and wp.dot(td, n) >= 0.0:
        ns = n
        tr = refract(d, ns, eta)
        td = wp.vec3(tr[0], tr[1], tr[2])
    f = float(1.0)
    if tr[3] > 0.5 and wp.dot(td, n) < 0.0:
        f = fresnel_dielectric(-wp.dot(ns, d), eta)
    rd = reflect(d, ns)
    if wp.dot(rd, n) < 0.0:
        rd = reflect(d, n)
    return rd, td, f


@wp.func
def beer_lambert(sigma: wp.vec3, dist: float) -> wp.vec3:
    """Transmittance through ``dist`` of a medium with absorption ``sigma``."""
    d = wp.max(dist, 0.0)
    return wp.vec3(wp.exp(-sigma[0] * d), wp.exp(-sigma[1] * d), wp.exp(-sigma[2] * d))


# ---------------------------------------------------------------------------
# NumPy twins (host reference, used by tests and by the host-side material
# conversion below).


def fresnel_reference(theta_i: float, n1: float, n2: float) -> float:
    """Exact unpolarised Fresnel reflectance from Snell's law (radians)."""
    s = n1 / n2 * math.sin(theta_i)
    if s >= 1.0:
        return 1.0
    theta_t = math.asin(s)
    ci, ct = math.cos(theta_i), math.cos(theta_t)
    rs = ((n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)) ** 2
    rp = ((n1 * ct - n2 * ci) / (n1 * ct + n2 * ci)) ** 2
    return 0.5 * (rs + rp)


def snell_reference(theta_i: float, n1: float, n2: float) -> float | None:
    """Refraction angle in radians, or None on total internal reflection."""
    s = n1 / n2 * math.sin(theta_i)
    if s > 1.0:
        return None
    return math.asin(s)


def absorption_sigma(colour, distance: float) -> np.ndarray:
    """Absorption coefficient that leaves ``colour`` after ``distance`` metres.

    This is how an artist colour plus a depth becomes Beer-Lambert sigma:
    light that travels ``distance`` through the liquid keeps ``colour`` of
    its energy per channel.
    """
    c = np.clip(np.asarray(colour, dtype=np.float64)[:3], 1.0e-4, 1.0)
    d = max(float(distance), 1.0e-6)
    return (-np.log(c) / d).astype(np.float32)
