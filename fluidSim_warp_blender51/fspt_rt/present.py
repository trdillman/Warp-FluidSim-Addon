"""Image output for the water tracer: guided a-trous filter, upscale, tonemap, 8-bit pack.

M1 uses this to hand a finished image to the timing harness and to Blender.
The a-trous pass here is the M0 test filter; M2 replaces it with temporal
accumulation and the full SVGF-style denoiser (spec v2 section 3.3).

No bpy imports allowed in this module.
"""

from __future__ import annotations

import warp as wp

wp.set_module_options({"enable_backward": False})


@wp.func
def _b3(a: int) -> float:
    if a == 0:
        return 0.375
    if a == 1 or a == -1:
        return 0.25
    return 0.0625


@wp.func
def _lum(c: wp.vec4) -> float:
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


@wp.kernel
def k_atrous(src: wp.array2d(dtype=wp.vec4), nd: wp.array2d(dtype=wp.vec4),
             flags: wp.array2d(dtype=wp.int32), step: int, width: int, height: int,
             dst: wp.array2d(dtype=wp.vec4)):
    y, x = wp.tid()
    c = src[y, x]
    g = nd[y, x]
    n = wp.vec3(g[0], g[1], g[2])
    fl = flags[y, x]
    acc = wp.vec4(0.0)
    wsum = float(0.0)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            xx = wp.clamp(x + dx * step, 0, width - 1)
            yy = wp.clamp(y + dy * step, 0, height - 1)
            s = src[yy, xx]
            gg = nd[yy, xx]
            if flags[yy, xx] != fl:
                continue
            n2 = wp.vec3(gg[0], gg[1], gg[2])
            nw = wp.pow(wp.max(wp.dot(n, n2), 0.0), 32.0)
            dw = wp.exp(-wp.abs(g[3] - gg[3]) / (0.05 * wp.max(g[3], 0.01) + 1.0e-4))
            lw = wp.exp(-wp.abs(_lum(c) - _lum(s)) / 4.0)
            wgt = _b3(dx) * _b3(dy) * nw * dw * lw
            acc += s * wgt
            wsum += wgt
    if wsum > 1.0e-8:
        dst[y, x] = acc / wsum
    else:
        dst[y, x] = c


@wp.func
def _tonemap(v: float, exposure: float) -> wp.uint32:
    e = wp.max(v * exposure, 0.0)
    m = e / (1.0 + e)
    # sRGB transfer
    s = float(0.0)
    if m <= 0.0031308:
        s = 12.92 * m
    else:
        s = 1.055 * wp.pow(m, 1.0 / 2.4) - 0.055
    return wp.uint32(int(wp.clamp(s, 0.0, 1.0) * 255.0 + 0.5))


@wp.kernel
def k_upscale_pack(src: wp.array2d(dtype=wp.vec4), width: int, height: int,
                   out_w: int, out_h: int, exposure: float, out: wp.array(dtype=wp.uint32)):
    """Bilinear upscale, Reinhard tonemap and sRGB, packed RGBA8 with row 0 at the bottom."""
    y, x = wp.tid()
    fx = (float(x) + 0.5) * float(width) / float(out_w) - 0.5
    fy = (float(y) + 0.5) * float(height) / float(out_h) - 0.5
    x0 = wp.clamp(int(wp.floor(fx)), 0, width - 1)
    y0 = wp.clamp(int(wp.floor(fy)), 0, height - 1)
    x1 = wp.min(x0 + 1, width - 1)
    y1 = wp.min(y0 + 1, height - 1)
    ax = wp.clamp(fx - float(x0), 0.0, 1.0)
    ay = wp.clamp(fy - float(y0), 0.0, 1.0)
    c = (src[y0, x0] * (1.0 - ax) + src[y0, x1] * ax) * (1.0 - ay) + (
        src[y1, x0] * (1.0 - ax) + src[y1, x1] * ax) * ay
    r = _tonemap(c[0], exposure)
    g = _tonemap(c[1], exposure)
    b = _tonemap(c[2], exposure)
    row = out_h - 1 - y
    out[row * out_w + x] = r + g * wp.uint32(256) + b * wp.uint32(65536) + wp.uint32(255) * wp.uint32(16777216)
