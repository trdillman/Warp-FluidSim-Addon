"""Water-aware path integrator (spec v2 section 3.2).

Per pixel, one camera sample:

* At liquid surfaces the first ``split_depth`` specular events follow both the
  reflected and the refracted ray, weighted by Fresnel, so the water itself is
  nearly noise-free at one sample. Later events pick one ray by Fresnel
  probability.
* Refracted segments inside the liquid lose light by Beer-Lambert absorption.
* Diffuse surfaces get one light sample per bounce (next-event estimation)
  mixed with BSDF sampling by MIS for the world; lamps are sampled directly.
  Shadow rays pass through the liquid with Fresnel transmission and
  absorption along a straight line (no caustics in Live).
* Russian roulette after ``rr_start`` bounces; hard cap ``max_bounces``.

No bpy imports allowed in this module.
"""

from __future__ import annotations

import warp as wp

from .field import SdfGrid, march_sdf, ray_box, sdf_inside, sdf_normal
from .lights import (
    LIGHT_DISK,
    LIGHT_POINT,
    LIGHT_RECT,
    LIGHT_SUN,
    Env,
    Light,
    env_eval,
    env_pdf,
    env_sample,
)
from .optics import beer_lambert, fresnel_dielectric, reflect, water_interface

wp.set_module_options({"enable_backward": False})

mat43 = wp.types.matrix(shape=(4, 3), dtype=wp.float32)

HIT_NONE = 0
HIT_FLUID = 1
HIT_MESH = 2

FLAG_FLUID = 1


@wp.struct
class Camera:
    origin: wp.vec3
    fwd: wp.vec3
    right: wp.vec3
    up: wp.vec3
    half_w: float     # perspective: tan(fov_x / 2); ortho: half width in metres
    half_h: float
    ortho: int


@wp.struct
class Water:
    ior: float
    sigma: wp.vec3     # Beer-Lambert absorption per metre
    tint: wp.vec3      # multiplies light at each refraction into the liquid
    roughness: float   # up to 0.1, by normal jitter


@wp.struct
class Material:
    base: wp.vec3
    emission: wp.vec3
    roughness: float
    metallic: float
    transmission: float
    ior: float


@wp.struct
class StaticScene:
    mesh: wp.uint64
    has_mesh: int
    tri_mat: wp.array(dtype=wp.int32)
    corner_normals: wp.array(dtype=wp.vec3)   # 3 per triangle
    materials: wp.array(dtype=Material)
    eps: float


@wp.struct
class Settings:
    max_bounces: int
    max_diffuse: int
    split_depth: int
    rr_start: int
    max_steps: int
    frame: int
    clamp: float       # max luminance of one indirect contribution (0 = off)
    num_lights: int


@wp.func
def lum3(c: wp.vec3) -> float:
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


@wp.func
def cwise(a: wp.vec3, b: wp.vec3) -> wp.vec3:
    return wp.vec3(a[0] * b[0], a[1] * b[1], a[2] * b[2])


@wp.func
def onb_from(n: wp.vec3, a: float, b: float, c: float) -> wp.vec3:
    """n * c + t * a + bt * b for an orthonormal basis around n."""
    s = wp.where(n[2] >= 0.0, 1.0, -1.0)
    k = -1.0 / (s + n[2])
    m = n[0] * n[1] * k
    t = wp.vec3(1.0 + s * n[0] * n[0] * k, s * m, -s * n[0])
    bt = wp.vec3(m, s + n[1] * n[1] * k, -n[1])
    return wp.normalize(t * a + bt * b + n * c)


@wp.func
def cosine_dir(n: wp.vec3, u1: float, u2: float) -> wp.vec3:
    r = wp.sqrt(u1)
    ph = 2.0 * wp.pi * u2
    return onb_from(n, r * wp.cos(ph), r * wp.sin(ph), wp.sqrt(wp.max(0.0, 1.0 - u1)))


@wp.func
def jitter_normal(n: wp.vec3, rough: float, u1: float, u2: float) -> wp.vec3:
    if rough <= 0.0:
        return n
    r = rough * wp.sqrt(u1)
    ph = 2.0 * wp.pi * u2
    return onb_from(n, r * wp.cos(ph), r * wp.sin(ph), 1.0)


@wp.func
def power_heuristic(a: float, b: float) -> float:
    a2 = a * a
    return a2 / wp.max(a2 + b * b, 1.0e-20)


@wp.struct
class Hit:
    kind: int
    t: float
    tfar: float
    face: int
    u: float
    v: float
    ng: wp.vec3


@wp.func
def _sdf_restart(p: wp.vec3, n: wp.vec3, d: wp.vec3, h: float) -> float:
    # Crossing a rounded world-space hit can require more than the nominal
    # offset. Convert its normal-projected rounding bound to ray distance.
    magnitude = wp.abs(p[0] * n[0]) + wp.abs(p[1] * n[1]) + wp.abs(p[2] * n[2])
    rounding = magnitude * 1.1920928955078125e-7
    return wp.max(1.0e-3 * h, rounding / wp.max(wp.abs(wp.dot(n, d)), 1.0e-4))


@wp.func
def scene_hit(g: SdfGrid, sc: StaticScene, st: Settings, o: wp.vec3, d: wp.vec3, tmax: float, sdf_start: float) -> Hit:
    h = Hit()
    h.kind = HIT_NONE
    h.t = tmax
    h.tfar = tmax
    h.face = -1
    if sc.has_mesh == 1:
        q = wp.mesh_query_ray(sc.mesh, o, d, tmax)
        if q.result:
            h.kind = HIT_MESH
            h.t = q.t
            h.tfar = q.t
            h.face = q.face
            h.u = q.u
            h.v = q.v
            h.ng = wp.normalize(q.normal)
    if g.enabled == 1:
        span = ray_box(o, d, g.lo, g.hi)
        t1 = wp.min(span[1], h.t)
        start = wp.max(span[0], sdf_start)
        if start < t1:
            r = march_sdf(g, o, d, start, t1, st.max_steps)
            if r[1] > 0.5 and r[0] < h.t:
                h.kind = HIT_FLUID
                h.t = r[0]
                h.tfar = r[0]
            elif h.kind == HIT_NONE:
                h.tfar = span[1]
    return h


@wp.func
def shadow(g: SdfGrid, sc: StaticScene, st: Settings, w: Water, o: wp.vec3, d: wp.vec3,
           dist: float, inw0: int) -> wp.vec3:
    """Transmittance from ``o`` towards a light ``dist`` away (straight line)."""
    if sc.has_mesh == 1:
        q = wp.mesh_query_ray(sc.mesh, o, d, dist)
        if q.result:
            return wp.vec3(0.0)
    tr = wp.vec3(1.0, 1.0, 1.0)
    if g.enabled == 0:
        return tr
    inw = inw0
    span = ray_box(o, d, g.lo, g.hi)
    t = span[0]
    tend = wp.min(span[1], dist)
    search = float(t)
    for _i in range(4):
        if t >= tend:
            break
        r = march_sdf(g, o, d, search, tend, st.max_steps)
        seg_end = tend
        if r[1] > 0.5:
            seg_end = r[0]
        if inw == 1:
            tr = cwise(tr, beer_lambert(w.sigma, seg_end - t))
        if r[1] < 0.5:
            return tr
        p = o + d * r[0]
        n = sdf_normal(g, p, d)
        eta = 1.0 / w.ior
        if inw == 1:
            eta = w.ior
        f = fresnel_dielectric(-wp.dot(n, d), eta)
        tr = tr * (1.0 - f)
        if inw == 0:
            tr = cwise(tr, w.tint)
        inw = 1 - inw
        t = r[0]
        restart = wp.max(_sdf_restart(p, n, d, g.h), t * 1.1920928955078125e-7)
        search = wp.min(tend, t + restart)
    if inw == 1 and t < tend:
        tr = cwise(tr, beer_lambert(w.sigma, tend - t))
    return tr


@wp.func
def direct_light(g: SdfGrid, sc: StaticScene, st: Settings, w: Water, env: Env,
                 lights: wp.array(dtype=Light), p: wp.vec3, n: wp.vec3, inw: int,
                 u: float, u1: float, u2: float, bsdf_continues: bool) -> wp.vec3:
    """One light sample at a diffuse point: incoming radiance * cos / pdf (no BSDF).

    ``u`` picks the world or a lamp, ``u1``/``u2`` place the sample.
    """
    res = wp.vec3(0.0)
    if env.enabled == 1 and u < env.select_prob:
        s = env_sample(env, u1, u2)
        dl = wp.vec3(s[0], s[1], s[2])
        pdf = s[3] * env.select_prob
        c = wp.dot(dl, n)
        if c > 0.0 and pdf > 0.0:
            tr = shadow(g, sc, st, w, p, dl, 1.0e30, inw)
            if lum3(tr) > 0.0:
                mis = float(1.0)
                if bsdf_continues:
                    mis = power_heuristic(pdf, c / wp.pi)
                res = cwise(env_eval(env, dl), tr) * (c * mis / pdf)
        return res
    if st.num_lights <= 0:
        return res
    target = u
    if env.enabled == 1:
        target = u - env.select_prob
    idx = int(0)
    for i in range(st.num_lights):
        if lights[i].cdf <= target:
            idx = i + 1
    idx = wp.min(idx, st.num_lights - 1)
    L = lights[idx]
    prob = wp.max(L.prob, 1.0e-6)
    if L.kind == LIGHT_SUN:
        # sample inside the sun's cone for soft shadows
        ct = 1.0 - u1 * (1.0 - L.cos_half)
        stt = wp.sqrt(wp.max(0.0, 1.0 - ct * ct))
        ph = 2.0 * wp.pi * u2
        dl = onb_from(L.normal, stt * wp.cos(ph), stt * wp.sin(ph), ct)
        c = wp.dot(dl, n)
        if c > 0.0:
            tr = shadow(g, sc, st, w, p, dl, 1.0e30, inw)
            res = cwise(L.emit, tr) * (c / prob)
    elif L.kind == LIGHT_POINT:
        dv = L.pos - p
        d2 = wp.max(wp.dot(dv, dv), 1.0e-8)
        dist = wp.sqrt(d2)
        dl = dv / dist
        c = wp.dot(dl, n)
        if c > 0.0:
            tr = shadow(g, sc, st, w, p, dl, dist - sc.eps, inw)
            res = cwise(L.emit, tr) * (c / (d2 * prob))
    elif L.kind == LIGHT_RECT or L.kind == LIGHT_DISK:
        a = 2.0 * u1 - 1.0
        b = 2.0 * u2 - 1.0
        if L.kind == LIGHT_DISK:
            r = wp.sqrt(u1)
            ph = 2.0 * wp.pi * u2
            a = r * wp.cos(ph)
            b = r * wp.sin(ph)
        q = L.pos + L.axis_u * a + L.axis_v * b
        dv = q - p
        d2 = wp.max(wp.dot(dv, dv), 1.0e-8)
        dist = wp.sqrt(d2)
        dl = dv / dist
        c = wp.dot(dl, n)
        cl = -wp.dot(dl, L.normal)
        if c > 0.0 and cl > 0.0:
            tr = shadow(g, sc, st, w, p, dl, dist - sc.eps, inw)
            res = cwise(L.emit, tr) * (c * cl * L.area / (d2 * prob))
    return res


@wp.func
def specular_lamps(lights: wp.array(dtype=Light), num: int, o: wp.vec3, d: wp.vec3,
                   tmax: float, water_end: float, sigma: wp.vec3, inw: int) -> wp.vec3:
    """Lamps seen directly along a specular ray (sun disk and area lamp faces)."""
    res = wp.vec3(0.0)
    for i in range(num):
        L = lights[i]
        if L.kind == LIGHT_SUN:
            if tmax >= 1.0e29 and wp.dot(d, L.normal) >= L.cos_half:
                emit = L.emit
                if inw == 1 and water_end < 1.0e29:
                    emit = cwise(emit, beer_lambert(sigma, water_end))
                res = res + emit / (2.0 * wp.pi * wp.max(1.0 - L.cos_half, 1.0e-8))
        elif L.kind == LIGHT_RECT or L.kind == LIGHT_DISK:
            dn = wp.dot(d, L.normal)
            if dn < 0.0:
                t = wp.dot(L.pos - o, L.normal) / dn
                if t > 0.0 and t < tmax:
                    q = o + d * t - L.pos
                    lu = wp.dot(L.axis_u, L.axis_u)
                    lv = wp.dot(L.axis_v, L.axis_v)
                    a = wp.dot(q, L.axis_u) / wp.max(lu, 1.0e-12)
                    b = wp.dot(q, L.axis_v) / wp.max(lv, 1.0e-12)
                    inside = wp.abs(a) <= 1.0 and wp.abs(b) <= 1.0
                    if L.kind == LIGHT_DISK:
                        inside = a * a + b * b <= 1.0
                    if inside:
                        emit = L.emit
                        if inw == 1:
                            emit = cwise(emit, beer_lambert(sigma, wp.min(t, water_end)))
                        res = res + emit
    return res


@wp.kernel
def trace_frame(
    g: SdfGrid,
    sc: StaticScene,
    env: Env,
    lights: wp.array(dtype=Light),
    w: Water,
    cam: Camera,
    st: Settings,
    width: int,
    height: int,
    color: wp.array2d(dtype=wp.vec4),
    albedo: wp.array2d(dtype=wp.vec4),
    normal_depth: wp.array2d(dtype=wp.vec4),
    flags: wp.array2d(dtype=wp.int32),
):
    y, x = wp.tid()
    rng = wp.rand_init(st.frame * 9781 + 17, y * width + x)
    sx = (2.0 * (float(x) + wp.randf(rng)) / float(width) - 1.0) * cam.half_w
    sy = (1.0 - 2.0 * (float(y) + wp.randf(rng)) / float(height)) * cam.half_h
    o0 = cam.origin
    d0 = wp.normalize(cam.fwd + cam.right * sx + cam.up * sy)
    if cam.ortho == 1:
        o0 = cam.origin + cam.right * sx + cam.up * sy
        d0 = cam.fwd

    # explicit path stack for the Fresnel split
    so = mat43()
    sd = mat43()
    sthr = mat43()
    s_inw = wp.vec4i()
    s_spec = wp.vec4i()
    s_depth = wp.vec4i()
    s_ddepth = wp.vec4i()
    s_sdf_start = wp.vec4()
    so[0, 0] = o0[0]
    so[0, 1] = o0[1]
    so[0, 2] = o0[2]
    sd[0, 0] = d0[0]
    sd[0, 1] = d0[1]
    sd[0, 2] = d0[2]
    sthr[0, 0] = 1.0
    sthr[0, 1] = 1.0
    sthr[0, 2] = 1.0
    s_inw[0] = sdf_inside(g, o0)
    s_spec[0] = 0
    s_depth[0] = 0
    s_ddepth[0] = 0
    sp = int(1)

    L = wp.vec3(0.0)
    aov_alb = wp.vec3(0.0)
    aov_n = -d0
    aov_t = float(1.0e6)
    flag = int(0)
    primary_alpha = float(1.0)

    while sp > 0:
        sp = sp - 1
        o = wp.vec3(so[sp, 0], so[sp, 1], so[sp, 2])
        d = wp.vec3(sd[sp, 0], sd[sp, 1], sd[sp, 2])
        thr = wp.vec3(sthr[sp, 0], sthr[sp, 1], sthr[sp, 2])
        inw = s_inw[sp]
        spec = s_spec[sp]
        depth = s_depth[sp]
        ddepth = s_ddepth[sp]
        last_spec = int(1)
        last_pdf = float(0.0)
        sdf_start = s_sdf_start[sp]
        while depth <= st.max_bounces:
            hit = scene_hit(g, sc, st, o, d, 1.0e30, sdf_start)
            sdf_start = 0.0
            lamp = wp.vec3(0.0)
            if last_spec == 1 and st.num_lights > 0:
                incoming = specular_lamps(lights, st.num_lights, o, d, hit.t, hit.tfar, w.sigma, inw)
                lamp = cwise(thr, incoming)
            if hit.kind == HIT_NONE:
                if inw == 1 and hit.tfar < 1.0e29:
                    thr = cwise(thr, beer_lambert(w.sigma, hit.tfar))
                le = env_eval(env, d)
                wgt = float(1.0)
                if last_spec == 0 and env.enabled == 1:
                    wgt = power_heuristic(last_pdf, env.select_prob * env_pdf(env, d))
                c = cwise(thr, le) * wgt + lamp
                if depth > 0 and st.clamp > 0.0 and lum3(c) > st.clamp:
                    c = c * (st.clamp / lum3(c))
                L = L + c
                if depth == 0:
                    primary_alpha = 0.0
                    aov_alb = le
                break
            if inw == 1:
                thr = cwise(thr, beer_lambert(w.sigma, hit.t))
            p = o + d * hit.t
            L = L + lamp

            if hit.kind == HIT_FLUID:
                n = sdf_normal(g, p, d)
                if depth == 0:
                    aov_n = n
                    aov_t = hit.t
                    aov_alb = wp.vec3(1.0, 1.0, 1.0)
                if spec == 0:
                    flag = flag | FLAG_FLUID
                ns = jitter_normal(n, w.roughness, wp.randf(rng), wp.randf(rng))
                eta = 1.0 / w.ior
                if inw == 1:
                    eta = w.ior
                rd, td, f = water_interface(d, n, ns, eta)
                # Keep the true origin for mesh tests and absorption. Only the
                # SDF search starts beyond the refined interface.
                o = p
                ttint = wp.vec3(1.0, 1.0, 1.0)
                if inw == 0:
                    ttint = w.tint
                if spec < st.split_depth and f < 1.0 and f > 0.0 and sp < 4:
                    tthr = cwise(thr, ttint) * (1.0 - f)
                    so[sp, 0] = p[0]
                    so[sp, 1] = p[1]
                    so[sp, 2] = p[2]
                    s_sdf_start[sp] = _sdf_restart(p, n, td, g.h)
                    sd[sp, 0] = td[0]
                    sd[sp, 1] = td[1]
                    sd[sp, 2] = td[2]
                    sthr[sp, 0] = tthr[0]
                    sthr[sp, 1] = tthr[1]
                    sthr[sp, 2] = tthr[2]
                    s_inw[sp] = 1 - inw
                    s_spec[sp] = spec + 1
                    s_depth[sp] = depth + 1
                    s_ddepth[sp] = ddepth
                    sp = sp + 1
                    thr = thr * f
                    d = rd
                else:
                    if wp.randf(rng) < f:
                        d = rd
                    else:
                        thr = cwise(thr, ttint)
                        d = td
                        inw = 1 - inw
                sdf_start = _sdf_restart(p, n, d, g.h)
                spec = spec + 1
                depth = depth + 1
                last_spec = 1
            else:
                mi = sc.tri_mat[hit.face]
                m = sc.materials[mi]
                ng = hit.ng
                if wp.dot(ng, d) > 0.0:
                    ng = -ng
                b0 = 1.0 - hit.u - hit.v
                nsh = wp.normalize(sc.corner_normals[3 * hit.face] * hit.u
                                   + sc.corner_normals[3 * hit.face + 1] * hit.v
                                   + sc.corner_normals[3 * hit.face + 2] * b0)
                if wp.dot(nsh, ng) < 0.0:
                    nsh = -nsh
                if depth == 0:
                    aov_n = nsh
                    aov_t = hit.t
                    aov_alb = m.base
                L = L + cwise(thr, m.emission)
                if m.transmission > 0.5:
                    # thin dielectric: reflect by Fresnel, otherwise pass straight through
                    f = fresnel_dielectric(-wp.dot(nsh, d), 1.0 / wp.max(m.ior, 1.0001))
                    if wp.randf(rng) < f:
                        d = reflect(d, nsh)
                        o = p + ng * sc.eps
                    else:
                        thr = cwise(thr, m.base)
                        o = p - ng * sc.eps
                    last_spec = 1
                    depth = depth + 1
                elif m.metallic > 0.5 and m.roughness < 0.2:
                    thr = cwise(thr, m.base)
                    d = reflect(d, nsh)
                    o = p + ng * sc.eps
                    last_spec = 1
                    depth = depth + 1
                else:
                    if ddepth >= st.max_diffuse:
                        break
                    po = p + ng * sc.eps
                    ua = wp.randf(rng)
                    ub = wp.randf(rng)
                    uc = wp.randf(rng)
                    continues = depth < st.max_bounces
                    dl = direct_light(g, sc, st, w, env, lights, po, nsh, inw, ua, ub, uc, continues)
                    c = cwise(cwise(thr, m.base), dl) * (1.0 / wp.pi)
                    if depth > 0 and st.clamp > 0.0 and lum3(c) > st.clamp:
                        c = c * (st.clamp / lum3(c))
                    L = L + c
                    if not continues:
                        break
                    nd = cosine_dir(nsh, wp.randf(rng), wp.randf(rng))
                    if wp.dot(nd, ng) <= 0.0:
                        break
                    last_pdf = wp.max(wp.dot(nd, nsh), 1.0e-6) / wp.pi
                    thr = cwise(thr, m.base)
                    o = po
                    d = nd
                    last_spec = 0
                    ddepth = ddepth + 1
                    depth = depth + 1
            if depth >= st.rr_start:
                q = wp.clamp(wp.max(thr[0], wp.max(thr[1], thr[2])), 0.05, 0.95)
                if wp.randf(rng) > q:
                    break
                thr = thr / q

    color[y, x] = wp.vec4(L[0], L[1], L[2], primary_alpha)
    albedo[y, x] = wp.vec4(aov_alb[0], aov_alb[1], aov_alb[2], 1.0)
    normal_depth[y, x] = wp.vec4(aov_n[0], aov_n[1], aov_n[2], aov_t)
    flags[y, x] = flag
