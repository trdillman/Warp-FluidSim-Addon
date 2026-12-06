"""Small ``gpu``/``blf`` drawing primitives shared by the Deck bar, palette and wheel.

Every function draws in region pixel space (a ``POST_PIXEL`` handler). ``gpu`` and
``blf`` are imported per call so the Deck modules import without Blender.
"""

from __future__ import annotations

import math

_SEGMENTS = 8  # per rounded corner


_SHADER = None
# Built GPU batches, keyed by primitive and geometry. The Deck redraws every frame
# during playback with mostly unchanged shapes, and building each shape's outline in
# Python plus a new batch every time cost a few milliseconds a frame. Colour is a
# uniform, so it is not part of the key.
_BATCHES: dict = {}
_BATCH_LIMIT = 1024


def _shader():
    global _SHADER
    if _SHADER is None:
        import gpu

        _SHADER = gpu.shader.from_builtin("UNIFORM_COLOR")
    return _SHADER


def clear_cache() -> None:
    """Forget cached shader and batches (on unregister, or after a GPU context change)."""
    global _SHADER
    _SHADER = None
    _BATCHES.clear()


def _build(vertices):
    from gpu_extras.batch import batch_for_shader

    return batch_for_shader(_shader(), "TRIS", {"pos": vertices})


def _draw_batch(batch, colour):
    import gpu

    shader = _shader()
    gpu.state.blend_set("ALPHA")
    shader.bind()
    shader.uniform_float("color", tuple(colour))
    batch.draw(shader)
    gpu.state.blend_set("NONE")


def _draw_tris(vertices, colour):
    if not vertices:
        return
    _draw_batch(_build(vertices), colour)


def _draw_cached(key, make_vertices, colour):
    """Draw the triangles ``make_vertices()`` returns, reusing the batch for ``key``."""
    batch = _BATCHES.get(key)
    if batch is None:
        vertices = make_vertices()
        if not vertices:
            return
        if len(_BATCHES) >= _BATCH_LIMIT:
            _BATCHES.clear()
        batch = _BATCHES[key] = _build(vertices)
    _draw_batch(batch, colour)


def _key(kind, *values):
    return (kind, *(round(float(v), 2) for v in values))


def _fan(centre, outline):
    tris = []
    for i in range(len(outline)):
        tris.extend((centre, outline[i], outline[(i + 1) % len(outline)]))
    return tris


def rounded_rect_outline(x0, y0, x1, y1, radius):
    radius = max(0.0, min(radius, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    corners = ((x1 - radius, y1 - radius, 0.0), (x0 + radius, y1 - radius, 90.0),
               (x0 + radius, y0 + radius, 180.0), (x1 - radius, y0 + radius, 270.0))
    points = []
    for cx, cy, start in corners:
        for step in range(_SEGMENTS + 1):
            angle = math.radians(start + 90.0 * step / _SEGMENTS)
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return points


def rounded_rect(x0, y0, x1, y1, radius, colour):
    _draw_cached(_key("rrect", x0, y0, x1, y1, radius),
                 lambda: _fan(((x0 + x1) / 2.0, (y0 + y1) / 2.0),
                              rounded_rect_outline(x0, y0, x1, y1, radius)), colour)


def rect(x0, y0, x1, y1, colour):
    _draw_cached(_key("rect", x0, y0, x1, y1),
                 lambda: [(x0, y0), (x1, y0), (x1, y1), (x0, y0), (x1, y1), (x0, y1)], colour)


def triangle(a, b, c, colour):
    _draw_cached(_key("tri", *a, *b, *c), lambda: [a, b, c], colour)


def circle(cx, cy, radius, colour, segments=32):
    def make():
        outline = [(cx + radius * math.cos(2 * math.pi * i / segments),
                    cy + radius * math.sin(2 * math.pi * i / segments)) for i in range(segments)]
        return _fan((cx, cy), outline)

    _draw_cached(_key("circle", cx, cy, radius, segments), make, colour)


def ring(cx, cy, radius, thickness, fraction, colour, segments=48, start=math.pi / 2):
    """An arc from ``start`` (12 o'clock), clockwise, covering ``fraction`` of the circle."""
    fraction = max(0.0, min(1.0, float(fraction)))
    count = max(1, int(segments * fraction))

    def make():
        inner, outer = radius - thickness / 2.0, radius + thickness / 2.0
        tris = []
        for i in range(count):
            a0 = start - 2 * math.pi * fraction * i / count
            a1 = start - 2 * math.pi * fraction * (i + 1) / count
            p0 = (cx + inner * math.cos(a0), cy + inner * math.sin(a0))
            p1 = (cx + outer * math.cos(a0), cy + outer * math.sin(a0))
            p2 = (cx + outer * math.cos(a1), cy + outer * math.sin(a1))
            p3 = (cx + inner * math.cos(a1), cy + inner * math.sin(a1))
            tris.extend((p0, p1, p2, p0, p2, p3))
        return tris

    # Keep progress quantization below a quarter pixel at the outer edge.
    steps = max(1, math.ceil(8 * math.pi * (radius + thickness / 2.0)))
    progress_key = round(fraction * steps)
    _draw_cached(
        (*_key("ring", cx, cy, radius, thickness, segments, start), steps, progress_key,
         fraction == 1.0),
        make, colour,
    )


def polyline(points, colour, width=1.5):
    """Connected line segments drawn as thin quads (no line-width state needed)."""
    tris = []
    half = width / 2.0
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        dx, dy = xb - xa, yb - ya
        length = math.hypot(dx, dy)
        if length <= 0.0:
            continue
        nx, ny = -dy / length * half, dx / length * half
        a, b = (xa + nx, ya + ny), (xb + nx, yb + ny)
        c, d = (xb - nx, yb - ny), (xa - nx, ya - ny)
        tris.extend((a, b, c, a, c, d))
    _draw_tris(tris, colour)


def text(x, y, string, size, colour):
    import blf

    blf.size(0, size)
    blf.color(0, *colour)
    blf.position(0, x, y, 0)
    blf.draw(0, str(string))


def text_width(string, size) -> float:
    import blf

    blf.size(0, size)
    return float(blf.dimensions(0, str(string))[0])
