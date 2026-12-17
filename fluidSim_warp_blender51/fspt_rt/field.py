"""Direct tracing of FluidSim's narrow-band render SDF (spec v2 section 3.1).

The renderer reads the solver's sparse leaf grid in place: no marching cubes,
no mesh copy, no acceleration structure rebuild. A dense one-byte-per-leaf
skip map lets rays jump whole 8x8x8 leaves that cannot hold the surface
(every allocated voxel in the leaf and its 26 neighbours has one sign), so
the grid itself is the acceleration structure.

Marching uses the solver's trilinear sampler (so hits sit exactly on the
zero level the mesher would extract); normals come from the gradient of a
tricubic B-spline over the 4x4x4 voxel neighbourhood, which keeps reflections
smooth across voxel faces.

No bpy imports allowed in this module.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import warp as wp

from ..sim.constants import LEAF_DIM, LEAF_VOLUME
from ..sim.fields import (
    leaf_linear_index,
    sample_scalar_trilinear,
    voxel_flat_index,
    voxel_floor,
    world_to_voxel,
)

wp.set_module_options({"enable_backward": False})

#: Value returned for samples with no allocated voxel near them ("far outside").
FAR = 1.0e6


@wp.struct
class SdfGrid:
    data: wp.array(dtype=float)
    table: wp.array(dtype=wp.int32)
    skip: wp.array(dtype=wp.uint8)
    vdim: wp.vec3i
    ldim: wp.vec3i
    origin: wp.vec3
    h: float
    scale: float
    outside: float
    lo: wp.vec3
    hi: wp.vec3
    enabled: int


# ---------------------------------------------------------------------------
# Skip map


@wp.kernel
def k_leaf_sign_mask(
    data: wp.array(dtype=float),
    coords: wp.array(dtype=wp.vec3i),
    ldim: wp.vec3i,
    mask: wp.array(dtype=wp.uint8),
):
    slot = wp.tid()
    m = int(0)
    base = slot * LEAF_VOLUME
    for i in range(LEAF_VOLUME):
        v = data[base + i]
        if v < 0.0:
            m = m | 1
        elif v >= 0.0:
            m = m | 2
    lc = coords[slot]
    if lc[0] >= 0 and lc[1] >= 0 and lc[2] >= 0 and lc[0] < ldim[0] and lc[1] < ldim[1] and lc[2] < ldim[2]:
        mask[leaf_linear_index(lc, ldim)] = wp.uint8(m)


@wp.kernel
def k_dilate_skip(mask: wp.array(dtype=wp.uint8), ldim: wp.vec3i, skip: wp.array(dtype=wp.uint8)):
    x, y, z = wp.tid()
    m = int(0)
    for dz in range(-1, 2):
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                xx = x + dx
                yy = y + dy
                zz = z + dz
                if xx < 0 or yy < 0 or zz < 0 or xx >= ldim[0] or yy >= ldim[1] or zz >= ldim[2]:
                    m = m | 2
                else:
                    m = m | int(mask[leaf_linear_index(wp.vec3i(xx, yy, zz), ldim)])
    s = wp.uint8(1)
    if m == 3:
        s = wp.uint8(0)
    skip[leaf_linear_index(wp.vec3i(x, y, z), ldim)] = s


# ---------------------------------------------------------------------------
# Sampling


@wp.func
def _sdf_value_local(g: SdfGrid, p: wp.vec3) -> float:
    v = sample_scalar_trilinear(g.data, g.table, g.vdim, g.ldim, p / g.h, FAR)
    if v >= 0.1 * FAR:
        return v
    return v * g.scale


@wp.func
def sdf_value(g: SdfGrid, p: wp.vec3) -> float:
    return _sdf_value_local(g, p - g.origin)


@wp.func
def _read(g: SdfGrid, ijk: wp.vec3i) -> float:
    flat = voxel_flat_index(g.table, g.vdim, g.ldim, ijk)
    if flat < 0:
        return g.outside
    return g.data[flat] * g.scale


@wp.func
def _bspline_w(f: float) -> wp.vec4:
    f2 = f * f
    f3 = f2 * f
    omf = 1.0 - f
    return wp.vec4(omf * omf * omf / 6.0, (3.0 * f3 - 6.0 * f2 + 4.0) / 6.0,
                   (-3.0 * f3 + 3.0 * f2 + 3.0 * f + 1.0) / 6.0, f3 / 6.0)


@wp.func
def _bspline_dw(f: float) -> wp.vec4:
    omf = 1.0 - f
    return wp.vec4(-0.5 * omf * omf, 0.5 * (3.0 * f * f - 4.0 * f),
                   0.5 * (-3.0 * f * f + 2.0 * f + 1.0), 0.5 * f * f)


@wp.func
def sdf_normal(g: SdfGrid, p: wp.vec3, d: wp.vec3) -> wp.vec3:
    """Unit surface normal at ``p`` facing against ``d`` (tricubic B-spline gradient)."""
    q = world_to_voxel(p, g.origin, g.h) - wp.vec3(0.5, 0.5, 0.5)
    b = voxel_floor(q)
    fx = q[0] - float(b[0])
    fy = q[1] - float(b[1])
    fz = q[2] - float(b[2])
    wx = _bspline_w(fx)
    wy = _bspline_w(fy)
    wz = _bspline_w(fz)
    dx = _bspline_dw(fx)
    dy = _bspline_dw(fy)
    dz = _bspline_dw(fz)
    gr = wp.vec3(0.0)
    for k in range(4):
        for j in range(4):
            for i in range(4):
                v = _read(g, wp.vec3i(b[0] + i - 1, b[1] + j - 1, b[2] + k - 1))
                gr = gr + v * wp.vec3(dx[i] * wy[j] * wz[k], wx[i] * dy[j] * wz[k], wx[i] * wy[j] * dz[k])
    gl = wp.length(gr)
    if gl < 1.0e-12:
        return -d
    n = gr / gl
    if wp.dot(n, d) > 0.0:
        n = -n
    return n


@wp.func
def _ray_slab(o: float, d: float, lo: float, hi: float) -> wp.vec2:
    if d == 0.0:
        if o < lo or o > hi:
            return wp.vec2(0.0, -1.0)
        return wp.vec2(0.0, 1.0e30)
    inv = 1.0 / d
    a = (lo - o) * inv
    b = (hi - o) * inv
    return wp.vec2(wp.min(a, b), wp.max(a, b))


@wp.func
def ray_box(o: wp.vec3, d: wp.vec3, lo: wp.vec3, hi: wp.vec3) -> wp.vec2:
    """(t_enter, t_exit) of a ray against an AABB, t_enter clamped at 0."""
    x = _ray_slab(o[0], d[0], lo[0], hi[0])
    y = _ray_slab(o[1], d[1], lo[1], hi[1])
    z = _ray_slab(o[2], d[2], lo[2], hi[2])
    return wp.vec2(wp.max(0.0, wp.max(x[0], wp.max(y[0], z[0]))), wp.min(x[1], wp.min(y[1], z[1])))


@wp.func
def _leaf_skippable(g: SdfGrid, p: wp.vec3) -> wp.vec4:
    """(1, leaf_lo) in grid-local coordinates if the leaf cannot contain the surface."""
    vp = p / g.h
    lx = int(wp.floor(vp[0] / float(LEAF_DIM)))
    ly = int(wp.floor(vp[1] / float(LEAF_DIM)))
    lz = int(wp.floor(vp[2] / float(LEAF_DIM)))
    if lx < 0 or ly < 0 or lz < 0 or lx >= g.ldim[0] or ly >= g.ldim[1] or lz >= g.ldim[2]:
        return wp.vec4(0.0)
    if g.skip[leaf_linear_index(wp.vec3i(lx, ly, lz), g.ldim)] == wp.uint8(0):
        return wp.vec4(0.0)
    s = float(LEAF_DIM) * g.h
    return wp.vec4(1.0, float(lx) * s, float(ly) * s, float(lz) * s)


@wp.func
def march_sdf(g: SdfGrid, o: wp.vec3, d: wp.vec3, t0: float, t1: float, max_steps: int) -> wp.vec3:
    """Find the first zero crossing of the SDF along o + t d in [t0, t1].

    Returns (t, hit, steps). Crossings in either direction count, so the
    same march finds where a refracted ray leaves the liquid.
    """
    steps = int(0)
    hit = float(0.0)
    # March relative to the grid and to the clipped interval's entry. Small
    # voxel steps stay representable even with a distant camera or grid.
    local_o = o - g.origin
    span = ray_box(local_o, d, g.lo - g.origin - wp.vec3(g.h), g.hi - g.origin + wp.vec3(g.h))
    start = wp.max(t0, span[0])
    end = wp.min(t1, span[1])
    if g.enabled == 0 or start > end:
        return wp.vec3(end, 0.0, 0.0)
    entry = local_o + d * start
    t = float(0.0)
    limit = end - start
    lsz = float(LEAF_DIM) * g.h
    prev = float(FAR)
    have_prev = int(0)
    last_step = float(0.0)
    while steps < max_steps:
        p = entry + d * t
        sk = _leaf_skippable(g, p)
        if sk[0] > 0.5 and t < limit:
            lo = wp.vec3(sk[1], sk[2], sk[3])
            ex = ray_box(entry, d, lo, lo + wp.vec3(lsz, lsz, lsz))
            exit_t = wp.max(ex[1], t)
            step = wp.max(1.0e-3 * g.h, exit_t * 1.1920928955078125e-7)
            t = wp.min(limit, exit_t + step)
            have_prev = 0
            steps += 1
            continue
        v = _sdf_value_local(g, p)
        if have_prev == 1:
            crossed = (v < 0.0 and prev >= 0.0 and prev < 0.1 * FAR) or (
                v >= 0.0 and v < 0.1 * FAR and prev < 0.0)
            if crossed:
                ta = t - last_step
                tb = float(t)
                va = float(prev)
                vb = float(v)
                tt = 0.5 * (ta + tb)
                for k in range(12):
                    tm = 0.5 * (ta + tb)
                    # Use a secant step first and alternate with bisection to
                    # retain a shrinking bracket for nonlinear samples.
                    if k % 2 == 0 and wp.abs(vb - va) > 1.0e-12:
                        tm = wp.clamp(ta - va * (tb - ta) / (vb - va), ta, tb)
                    vm = _sdf_value_local(g, entry + d * tm)
                    tt = tm
                    if wp.abs(vm) < 1.0e-5 * g.h:
                        break
                    if (vm < 0.0) == (va < 0.0):
                        ta = tm
                        va = vm
                    else:
                        tb = tm
                        vb = vm
                if wp.abs(vb - va) > 1.0e-12:
                    tt = wp.clamp(ta - va * (tb - ta) / (vb - va), ta, tb)
                t = tt
                hit = 1.0
                break
        if t >= limit:
            break
        a = wp.abs(v)
        step = float(0.0)
        if a >= 0.1 * FAR:
            step = 2.0 * g.h
        else:
            step = wp.max(a * 0.8, 0.3 * g.h)
        next_t = wp.min(t + step, limit)
        last_step = next_t - t
        prev = v
        have_prev = 1
        t = next_t
        steps += 1
    return wp.vec3(wp.min(start + t, end), hit, float(steps))


@wp.func
def sdf_inside(g: SdfGrid, p: wp.vec3) -> int:
    if g.enabled == 0:
        return 0
    v = sdf_value(g, p)
    if v < 0.0:
        return 1
    return 0


# ---------------------------------------------------------------------------
# Host side


@dataclass
class SdfSnapshot:
    """Host description of one SDF state, ready to bind to :class:`SdfGrid`."""

    grid: SdfGrid
    active_leaves: int
    voxel_size: float
    bounds_lo: tuple
    bounds_hi: tuple


def empty_grid(device) -> SdfGrid:
    g = SdfGrid()
    g.data = wp.zeros(1, dtype=float, device=device)
    g.table = wp.full(1, -1, dtype=wp.int32, device=device)
    g.skip = wp.ones(1, dtype=wp.uint8, device=device)
    g.vdim = wp.vec3i(1, 1, 1)
    g.ldim = wp.vec3i(1, 1, 1)
    g.origin = wp.vec3(0.0, 0.0, 0.0)
    g.h = 1.0
    g.scale = 1.0
    g.outside = 1.0
    g.lo = wp.vec3(0.0, 0.0, 0.0)
    g.hi = wp.vec3(0.0, 0.0, 0.0)
    g.enabled = 0
    return g


def bind_sparse_sdf(data, leaf_table, leaf_coords, active_leaves: int, voxels_dim, leaves_dim,
                    origin, voxel_size: float, device, scale: float = 1.0,
                    skip=None) -> SdfSnapshot:
    """Bind sparse leaf-grid arrays (already on ``device``) as a traceable SDF.

    ``data``/``leaf_table``/``leaf_coords`` are the solver's own arrays or a
    renderer-owned copy of them; nothing is copied here except the per-leaf
    skip map, built on the GPU.
    """
    n = int(active_leaves)
    h = float(voxel_size)
    vdim = wp.vec3i(int(voxels_dim[0]), int(voxels_dim[1]), int(voxels_dim[2]))
    ldim = wp.vec3i(int(leaves_dim[0]), int(leaves_dim[1]), int(leaves_dim[2]))
    nleaf_cells = int(ldim[0]) * int(ldim[1]) * int(ldim[2])
    coords_np = leaf_coords.numpy()[:n] if n > 0 else np.zeros((0, 3), dtype=np.int32)
    if skip is None or skip.shape[0] != nleaf_cells:
        skip = wp.empty(nleaf_cells, dtype=wp.uint8, device=device)
    mask = wp.full(nleaf_cells, 2, dtype=wp.uint8, device=device)
    if n > 0:
        wp.launch(k_leaf_sign_mask, dim=n, inputs=[data, leaf_coords, ldim, mask], device=device)
    wp.launch(k_dilate_skip, dim=(int(ldim[0]), int(ldim[1]), int(ldim[2])), inputs=[mask, ldim, skip], device=device)
    org = np.array([float(origin[0]), float(origin[1]), float(origin[2])], dtype=np.float64)
    if n > 0:
        lo = org + coords_np.min(axis=0) * LEAF_DIM * h
        hi = org + (coords_np.max(axis=0) + 1) * LEAF_DIM * h
    else:
        lo = hi = org
    g = SdfGrid()
    g.data = data
    g.table = leaf_table
    g.skip = skip
    g.vdim = vdim
    g.ldim = ldim
    g.origin = wp.vec3(*[float(x) for x in org])
    g.h = h
    g.scale = float(scale)
    g.outside = 4.0 * h
    g.lo = wp.vec3(*[float(x) for x in lo])
    g.hi = wp.vec3(*[float(x) for x in hi])
    g.enabled = 1 if n > 0 else 0
    return SdfSnapshot(grid=g, active_leaves=n, voxel_size=h,
                       bounds_lo=tuple(float(x) for x in lo), bounds_hi=tuple(float(x) for x in hi))


def bind_render_sdf(surface_pipeline, device, skip=None) -> SdfSnapshot:
    """Bind ``SurfacePipeline.render_sdf`` in place (no copy)."""
    field = surface_pipeline.render_sdf
    grid = field.grid
    return bind_sparse_sdf(field.data, grid.leaf_table, grid.leaf_coords, int(grid.active_leaf_count),
                           grid.voxels_dim, grid.leaves_dim, grid.origin, float(grid.voxel_size),
                           device, scale=1.0, skip=skip)


def build_sparse_from_function(fn, origin, voxel_size: float, voxels_dim, band: float, device):
    """Test helper: sample an analytic SDF ``fn(points)->values`` into a sparse leaf grid.

    Leaves are allocated where any voxel lies within ``band`` of the surface,
    mirroring the solver's narrow band. Values are stored in world units.
    """
    vdim = np.asarray(voxels_dim, dtype=np.int64)
    ldim = (vdim + LEAF_DIM - 1) // LEAF_DIM
    h = float(voxel_size)
    org = np.asarray(origin, dtype=np.float64)
    table = -np.ones(int(np.prod(ldim)), dtype=np.int32)
    coords = []
    blocks = []
    li = np.arange(LEAF_DIM)
    # x fastest inside a leaf
    lz, ly, lx = np.meshgrid(li, li, li, indexing="ij")
    local = np.stack([lx.ravel(), ly.ravel(), lz.ravel()], axis=1)
    for z in range(int(ldim[2])):
        for y in range(int(ldim[1])):
            for x in range(int(ldim[0])):
                ijk = local + np.array([x, y, z]) * LEAF_DIM
                pts = org + (ijk + 0.5) * h
                vals = np.asarray(fn(pts), dtype=np.float64)
                inside_dom = (ijk < vdim).all(axis=1)
                if not inside_dom.any() or vals[inside_dom].min() > band:  # keep the liquid's interior leaves
                    continue
                vals = np.clip(vals, -band, band)
                table[x + ldim[0] * (y + ldim[1] * z)] = len(coords)
                coords.append((x, y, z))
                blocks.append(vals.astype(np.float32))
    data = np.concatenate(blocks) if blocks else np.zeros(LEAF_VOLUME, dtype=np.float32)
    coords_np = np.asarray(coords, dtype=np.int32).reshape(-1, 3)
    d_data = wp.array(data, dtype=float, device=device)
    d_table = wp.array(table, dtype=wp.int32, device=device)
    d_coords = wp.array(coords_np if len(coords_np) else np.zeros((1, 3), np.int32), dtype=wp.vec3i, device=device)
    snap = bind_sparse_sdf(d_data, d_table, d_coords, len(coords), tuple(int(v) for v in vdim),
                           tuple(int(v) for v in ldim), tuple(org), h, device, scale=1.0)
    snap._keep = (d_data, d_table, d_coords)  # type: ignore[attr-defined]
    return snap
