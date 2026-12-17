"""World (colour or HDRI) and lamp lighting for the water tracer.

The HDRI is importance sampled with the usual piecewise-constant 2D
distribution (rows weighted by sin(theta)), so next-event estimation can be
mixed with BSDF sampling by MIS. Lamps follow Blender's units: sun strength
is irradiance in W/m^2, area lamp power P gives radiance P / (area * pi),
and point lamp power P gives intensity P / (4 pi^2) as Cycles does.

Equirectangular mapping matches Cycles: u = 0.5 - atan2(y, x) / 2pi,
v = 1 - acos(z) / pi, image rows stored bottom-up like Blender pixels.

No bpy imports allowed in this module.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import warp as wp

wp.set_module_options({"enable_backward": False})

LIGHT_SUN = 0
LIGHT_POINT = 1
LIGHT_RECT = 2
LIGHT_DISK = 3

PI = math.pi


@wp.struct
class Env:
    mode: int            # 0 = uniform colour, 1 = equirect image
    colour: wp.vec3
    strength: float
    rot_z: float         # radians, rotation of the image about +Z
    image: wp.array2d(dtype=wp.vec3)
    width: int
    height: int
    marginal: wp.array(dtype=float)       # height + 1
    conditional: wp.array2d(dtype=float)  # height x (width + 1)
    row_integral: wp.array(dtype=float)   # height
    total: float                          # integral of the weighted image (uv space)
    select_prob: float                    # probability NEE picks the world
    enabled: int


@wp.struct
class Light:
    kind: int
    pos: wp.vec3
    normal: wp.vec3      # sun: unit direction towards the sun; area: emitting side
    axis_u: wp.vec3      # area: half extent vectors
    axis_v: wp.vec3
    emit: wp.vec3        # sun: irradiance; point: intensity; area: radiance
    cos_half: float      # sun: cosine of half the angular diameter
    area: float
    cdf: float           # cumulative selection probability (inclusive)
    prob: float


# ---------------------------------------------------------------------------
# World


@wp.func
def dir_to_uv(d: wp.vec3, rot_z: float) -> wp.vec2:
    phi = wp.atan2(d[1], d[0]) - rot_z
    u = 0.5 - phi / (2.0 * wp.pi)
    u = u - wp.floor(u)
    v = 1.0 - wp.acos(wp.clamp(d[2], -1.0, 1.0)) / wp.pi
    return wp.vec2(u, v)


@wp.func
def uv_to_dir(u: float, v: float, rot_z: float) -> wp.vec3:
    theta = wp.pi * (1.0 - v)
    phi = wp.pi * (1.0 - 2.0 * u) + rot_z
    st = wp.sin(theta)
    return wp.vec3(st * wp.cos(phi), st * wp.sin(phi), wp.cos(theta))


@wp.func
def _texel(env: Env, x: int, y: int) -> wp.vec3:
    xx = x % env.width
    if xx < 0:
        xx = xx + env.width
    yy = wp.clamp(y, 0, env.height - 1)
    return env.image[yy, xx]


@wp.func
def env_eval(env: Env, d: wp.vec3) -> wp.vec3:
    if env.mode == 0:
        return env.colour * env.strength
    uv = dir_to_uv(d, env.rot_z)
    fx = uv[0] * float(env.width) - 0.5
    fy = uv[1] * float(env.height) - 0.5
    x0 = int(wp.floor(fx))
    y0 = int(wp.floor(fy))
    ax = fx - float(x0)
    ay = fy - float(y0)
    c = (_texel(env, x0, y0) * (1.0 - ax) + _texel(env, x0 + 1, y0) * ax) * (1.0 - ay) + (
        _texel(env, x0, y0 + 1) * (1.0 - ax) + _texel(env, x0 + 1, y0 + 1) * ax) * ay
    return c * env.strength


@wp.func
def _upper_bound(cdf: wp.array(dtype=float), n: int, u: float) -> int:
    """Largest i in [0, n-1] with cdf[i] <= u (cdf has n + 1 entries, cdf[0] = 0)."""
    lo = int(0)
    hi = int(n)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cdf[mid] <= u:
            lo = mid
        else:
            hi = mid
    return lo


@wp.func
def _upper_bound_row(cdf: wp.array2d(dtype=float), row: int, n: int, u: float) -> int:
    lo = int(0)
    hi = int(n)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cdf[row, mid] <= u:
            lo = mid
        else:
            hi = mid
    return lo


@wp.func
def env_pdf(env: Env, d: wp.vec3) -> float:
    """Solid-angle pdf of :func:`env_sample` for direction ``d``."""
    if env.mode == 0:
        return 1.0 / (4.0 * wp.pi)
    uv = dir_to_uv(d, env.rot_z)
    x = wp.clamp(int(uv[0] * float(env.width)), 0, env.width - 1)
    y = wp.clamp(int(uv[1] * float(env.height)), 0, env.height - 1)
    st = wp.sin(wp.pi * (1.0 - uv[1]))
    if st <= 1.0e-6 or env.total <= 0.0:
        return 0.0
    f = (env.conditional[y, x + 1] - env.conditional[y, x]) * env.row_integral[y] * float(env.width) * float(env.height)
    pdf_uv = f / env.total
    return pdf_uv / (2.0 * wp.pi * wp.pi * st)


@wp.func
def env_sample(env: Env, u1: float, u2: float) -> wp.vec4:
    """Direction (xyz) and solid-angle pdf (w) drawn in proportion to the world's light."""
    if env.mode == 0:
        z = 1.0 - 2.0 * u1
        r = wp.sqrt(wp.max(0.0, 1.0 - z * z))
        ph = 2.0 * wp.pi * u2
        return wp.vec4(r * wp.cos(ph), r * wp.sin(ph), z, 1.0 / (4.0 * wp.pi))
    y = _upper_bound(env.marginal, env.height, u1)
    m0 = env.marginal[y]
    m1 = env.marginal[y + 1]
    dv = (u1 - m0) / wp.max(m1 - m0, 1.0e-12)
    x = _upper_bound_row(env.conditional, y, env.width, u2)
    c0 = env.conditional[y, x]
    c1 = env.conditional[y, x + 1]
    du = (u2 - c0) / wp.max(c1 - c0, 1.0e-12)
    u = (float(x) + wp.clamp(du, 0.0, 1.0)) / float(env.width)
    v = (float(y) + wp.clamp(dv, 0.0, 1.0)) / float(env.height)
    d = uv_to_dir(u, v, env.rot_z)
    return wp.vec4(d[0], d[1], d[2], env_pdf(env, d))


# ---------------------------------------------------------------------------
# Host side


@dataclass
class EnvSpec:
    """World lighting as read from Blender (or built by a test)."""

    colour: tuple = (0.05, 0.05, 0.05)
    strength: float = 1.0
    image: np.ndarray | None = None   # (H, W, 3) float32, rows bottom-up
    rot_z: float = 0.0


@dataclass
class LightSpec:
    kind: int
    pos: tuple = (0.0, 0.0, 0.0)
    normal: tuple = (0.0, 0.0, 1.0)
    axis_u: tuple = (0.5, 0.0, 0.0)
    axis_v: tuple = (0.0, 0.5, 0.0)
    colour: tuple = (1.0, 1.0, 1.0)
    strength: float = 1.0      # sun: W/m^2; point/area: W
    angle: float = math.radians(0.526)   # sun angular diameter
    extra: dict = field(default_factory=dict)


def _lum(c) -> float:
    c = np.asarray(c, dtype=np.float64)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def _hdr_pixels(image) -> np.ndarray:
    rgb = np.asarray(image, dtype=np.float32)[..., :3]
    return np.ascontiguousarray(np.nan_to_num(np.maximum(rgb, 0.0), nan=0.0, posinf=0.0))


def build_env(spec: EnvSpec, device, select_prob: float = 0.5) -> Env:
    e = Env()
    e.colour = wp.vec3(*[float(x) for x in spec.colour[:3]])
    e.strength = float(spec.strength)
    e.rot_z = float(spec.rot_z)
    e.select_prob = float(select_prob)
    if spec.image is None:
        e.mode = 0
        e.image = wp.zeros((1, 1), dtype=wp.vec3, device=device)
        e.width = 1
        e.height = 1
        e.marginal = wp.array([0.0, 1.0], dtype=float, device=device)
        e.conditional = wp.array(np.array([[0.0, 1.0]], dtype=np.float32), dtype=float, device=device)
        e.row_integral = wp.ones(1, dtype=float, device=device)
        e.total = 1.0
    else:
        img = _hdr_pixels(spec.image)
        hgt, wid = img.shape[:2]
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        v = (np.arange(hgt) + 0.5) / hgt
        sin_t = np.sin(np.pi * (1.0 - v))
        f = (lum * sin_t[:, None]).astype(np.float64) + 1.0e-8
        row_sum = f.sum(axis=1)
        cond = np.zeros((hgt, wid + 1), dtype=np.float64)
        cond[:, 1:] = np.cumsum(f, axis=1) / row_sum[:, None]
        cond[:, -1] = 1.0
        marg = np.zeros(hgt + 1, dtype=np.float64)
        marg[1:] = np.cumsum(row_sum) / row_sum.sum()
        marg[-1] = 1.0
        # f(x, y) = (cond[y, x+1]-cond[y, x]) * row_integral[y] * W * H recovers the
        # per-texel weight in uv measure when row_integral[y] = row_sum / (W * H).
        row_integral = row_sum / (wid * hgt)
        total = float(row_sum.sum()) / (wid * hgt)
        e.mode = 1
        e.image = wp.array(img, dtype=wp.vec3, device=device)
        e.width = int(wid)
        e.height = int(hgt)
        e.marginal = wp.array(marg.astype(np.float32), dtype=float, device=device)
        e.conditional = wp.array(cond.astype(np.float32), dtype=float, device=device)
        e.row_integral = wp.array(row_integral.astype(np.float32), dtype=float, device=device)
        e.total = total
    e.enabled = 1
    return e


def env_power_estimate(spec: EnvSpec) -> float:
    """Mean world luminance times strength (a relative weight for light selection)."""
    if spec.image is None:
        return _lum(spec.colour) * float(spec.strength) * PI
    img = _hdr_pixels(spec.image)
    hgt = img.shape[0]
    v = (np.arange(hgt) + 0.5) / hgt
    w = np.sin(np.pi * (1.0 - v))[:, None]
    lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
    return float((lum * w).sum() / max(w.sum() * img.shape[1], 1e-12)) * float(spec.strength) * PI


def light_emit(spec: LightSpec) -> tuple[np.ndarray, float]:
    """(emission vector in kernel units, area) for a Blender lamp."""
    col = np.asarray(spec.colour, dtype=np.float64)[:3]
    if spec.kind == LIGHT_SUN:
        return col * float(spec.strength), 0.0
    if spec.kind == LIGHT_POINT:
        return col * float(spec.strength) / (4.0 * PI * PI), 0.0
    au = np.linalg.norm(spec.axis_u) * 2.0
    av = np.linalg.norm(spec.axis_v) * 2.0
    area = au * av if spec.kind == LIGHT_RECT else PI * (au * 0.5) * (av * 0.5)
    area = max(area, 1e-8)
    return col * float(spec.strength) / (area * PI), float(area)


def build_lights(specs: list[LightSpec], env: EnvSpec | None, scene_radius: float, device):
    """Return (lights array, count, world selection probability).

    Selection is proportional to a rough power estimate seen from the scene:
    sun irradiance, lamp power spread over the scene's bounding sphere, and
    the world's mean radiance.
    """
    weights = []
    r2 = max(scene_radius, 1e-3) ** 2
    for s in specs:
        emit, area = light_emit(s)
        if s.kind == LIGHT_SUN:
            w = _lum(emit)
        elif s.kind == LIGHT_POINT:
            w = _lum(emit) * 4.0 * PI * PI / (4.0 * PI * r2)
        else:
            w = _lum(emit) * area * PI / (4.0 * PI * r2)
        weights.append(max(w, 0.0))
    w_env = env_power_estimate(env) if env is not None else 0.0
    total = sum(weights) + w_env
    if total <= 0.0:
        total = 1.0
        w_env = 1.0 if env is not None else 0.0
    arr = []
    acc = 0.0
    for s, w in zip(specs, weights):
        emit, area = light_emit(s)
        L = Light()
        L.kind = int(s.kind)
        L.pos = wp.vec3(*[float(x) for x in s.pos])
        n = np.asarray(s.normal, dtype=np.float64)
        n = n / max(np.linalg.norm(n), 1e-12)
        L.normal = wp.vec3(*[float(x) for x in n])
        L.axis_u = wp.vec3(*[float(x) for x in s.axis_u])
        L.axis_v = wp.vec3(*[float(x) for x in s.axis_v])
        L.emit = wp.vec3(*[float(x) for x in emit])
        L.cos_half = float(math.cos(0.5 * max(float(s.angle), 1e-4)))
        L.area = float(area)
        p = w / total
        acc += p
        L.cdf = float(acc)
        L.prob = float(p)
        arr.append(L)
    if not arr:
        dummy = Light()
        dummy.kind = -1
        dummy.cdf = 0.0
        dummy.prob = 0.0
        arr.append(dummy)
    lights = wp.array(arr, dtype=Light, device=device)
    return lights, len(specs), (w_env / total) if env is not None else 0.0
