"""Short-lived evaluated Blender geometry and explicit coordinate policies.

Consumers own their copied arrays, never the temporary Blender mesh. Point
inputs deliberately use the original transform; region inputs use the evaluated
transform, except Dynamic colliders which supply their authored rest matrix.
Cache identity reads local coordinates and fingerprints its own authored matrix.
"""

from contextlib import contextmanager
from enum import Enum

import numpy as np


def builtin_array(mesh, name, count):
    """Blender's own attribute array ``name`` holding ``count`` values, else ``None``.

    ``foreach_get`` / ``foreach_set`` on it copies the block when the buffer type
    matches, where the ``vertices`` / ``loops`` accessors walk element by element.
    ``None`` (data-only adapters, an unexpected size) means use those accessors.
    """
    get = getattr(getattr(mesh, "attributes", None), "get", None)
    attribute = get(name) if get is not None else None
    if attribute is None or len(attribute.data) != count:
        return None
    return attribute.data


def read_positions(mesh):
    """Local vertex positions of ``mesh`` as a new float32 ``(n, 3)`` array."""
    count = len(mesh.vertices)
    values = np.empty(count * 3, dtype=np.float32)
    data = builtin_array(mesh, "position", count)
    if data is None:
        mesh.vertices.foreach_get("co", values)
    else:
        data.foreach_get("vector", values)
    return values.reshape(count, 3)


def read_triangle_vertices(mesh):
    """Vertex indices of ``mesh.loop_triangles`` as a new int32 ``(n, 3)`` array.

    Call ``mesh.calc_loop_triangles()`` first. ``loop_triangles`` can only give
    vertex indices slowly, so take each triangle's face corners and look their
    vertices up. The C ``int`` dtypes are what Blender copies as a block.
    """
    count = len(mesh.loop_triangles) * 3
    loops = getattr(mesh, "loops", None)
    corner_data = (None if loops is None
                   else builtin_array(mesh, ".corner_vert", len(loops)))
    if corner_data is None:
        values = np.empty(count, dtype=np.int32)
        mesh.loop_triangles.foreach_get("vertices", values)
    else:
        corner_vertices = np.empty(len(loops), dtype=np.intc)
        corner_data.foreach_get("value", corner_vertices)
        corners = np.empty(count, dtype=np.uintc)
        mesh.loop_triangles.foreach_get("loops", corners)
        values = corner_vertices[corners].astype(np.int32, copy=False)
    return np.ascontiguousarray(values, dtype=np.int32).reshape(-1, 3)


class TransformPolicy(Enum):
    ORIGINAL = "original"
    EVALUATED = "evaluated"


class EvaluatedGeometry:
    def __init__(self, obj, depsgraph):
        self.original = obj
        self.evaluated = obj.evaluated_get(depsgraph) if depsgraph is not None else obj

    def world_matrix(self, policy, *, override=None):
        if override is not None:
            matrix = override
        elif policy is TransformPolicy.ORIGINAL:
            matrix = self.original.matrix_world
        elif policy is TransformPolicy.EVALUATED:
            matrix = self.evaluated.matrix_world
        else:
            raise ValueError(f"Unknown geometry transform policy: {policy!r}")
        return np.array(matrix, dtype=np.float32, copy=True)

    @contextmanager
    def mesh(self, *, data_fallback=False, tolerate_release_error=False):
        """Acquire once and release on every exit after successful acquisition.

        Identity also supports non-Blender data-only adapters and historically
        tolerates an already-invalidated mesh at release. Simulation consumers
        retain strict release errors. Neither policy changes captured bytes.
        """
        evaluated = self.evaluated
        temporary = hasattr(evaluated, "to_mesh")
        if not temporary and not data_fallback:
            raise AttributeError("Evaluated object has no to_mesh")
        mesh = evaluated.to_mesh() if temporary else evaluated.data
        try:
            yield mesh
        finally:
            if mesh is not None and temporary and hasattr(evaluated, "to_mesh_clear"):
                try:
                    evaluated.to_mesh_clear()
                except RuntimeError:
                    if not tolerate_release_error:
                        raise
