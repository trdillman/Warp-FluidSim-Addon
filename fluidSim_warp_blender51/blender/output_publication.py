"""Deep owner of persistent Blender simulation output.

Output Preparation creates persistent IDs and schemas. Payload adapters perform
live readback or normalize cache facts. Output Publication mutates Blender IDs
from an owned payload and cannot reacquire solver or Warp state.
"""

from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
import itertools
import sys

import numpy as np

from ..sim.attributes import (
    ATTRIBUTE_ALIASES,
    ATTRIBUTE_SPECS,
    cache_attribute_name,
    enabled_attribute_keys,
    validate_attribute_values,
)
from ..sim.constants import TIMER_PHASE_SLOTS
from ..sim.whitewater_types import (
    LEGACY_UNCLASSIFIED,
    WhitewaterType,
    partition_type_indices,
    validate_type_values,
)
from .evaluated_geometry import builtin_array
from .scene_access import active_domain_object, active_domain_settings, scene_identity

SURFACE_NAME = "FluidSim Surface"
PARTICLES_NAME = "FluidSim Particles"
WHITEWATER_NAME = "FluidSim Whitewater"
FOAM_NAME = "FluidSim Foam"
BUBBLES_NAME = "FluidSim Bubbles"
SPRAY_NAME = "FluidSim Spray"
WHITEWATER_OUTPUT_NAMES = (
    WHITEWATER_NAME, FOAM_NAME, BUBBLES_NAME, SPRAY_NAME,
)
COLOR_ATTR = "display_color"
_VISUALIZATION_VALUE_KEY = "__visualization__"
# Live point count of a padded output cloud; see _swap_points.
POINT_COUNT_TAG = "fluidsim_live_point_count"


@dataclass(frozen=True)
class RenderInputSyncResult:
    """Recoverable render-input synchronization outcome after publication."""

    synchronized: bool
    phase: str = "RENDER_INPUT_SYNC"
    exception: Exception | None = None

    @property
    def warning(self) -> str:
        if self.synchronized or self.exception is None:
            return ""
        return (
            f"Render input synchronization failed: "
            f"{type(self.exception).__name__}: {self.exception}"
        )


def _sync_render_inputs(scene) -> RenderInputSyncResult:
    """Synchronize render adapters without discarding publication success."""
    try:
        from .geometry_nodes import sync_render_inputs

        sync_render_inputs(scene)
    except Exception as exc:  # noqa: BLE001 - returned to recovery boundaries
        return RenderInputSyncResult(False, exception=exc)
    return RenderInputSyncResult(True)


LEGACY_UNCLASSIFIED_COUNT_TAG = "fluidsim_legacy_unclassified_count"
# Headroom keeps steady-state waste near 15% of ~32 B/point.
_POINT_CAPACITY_HEADROOM = 1.15
_POINT_CAPACITY_PAD = 256
_MIN_POINT_CAPACITY = 1024
# Depth of active hold_point_capacity() blocks; while positive, a cloud that
# could shrink keeps its datablock (an export samples one datablock per range).
_CAPACITY_HOLDS = 0

_MANAGED_ATTRIBUTE_NAMES = frozenset(
    {spec.blender_name for spec in ATTRIBUTE_SPECS.values()}
    | set(ATTRIBUTE_ALIASES) | {COLOR_ATTR}
)


def _attribute_property(data_type):
    return {
        "FLOAT": "value",
        "INT": "value",
        "FLOAT_VECTOR": "vector",
        "FLOAT_COLOR": "color",
    }[data_type]


def _rna_int_buffer(values, *, unsigned=False):
    """Expose contiguous int32 data with Blender's exact bulk-buffer format.

    Windows NumPy can expose int32 as 'l'; RNA requires 'i' or 'I' and
    otherwise converts every element in Python. Recast the same bytes.
    """
    return memoryview(values).cast("B").cast("I" if unsigned else "i")


class _PaddedScratch:
    """Reusable zero-padded host buffers for capacity-sized bulk uploads.

    Point outputs are padded to their capacity, so every published frame used
    to allocate (and page-fault) several capacity-sized arrays. ``foreach_set``
    copies synchronously, so one buffer per shape can be reused: ``take``
    re-zeroes only the rows the previous user wrote beyond the new live count,
    keeping the padding exactly zero.
    """

    _MAX_BUFFERS = 16

    def __init__(self):
        self._buffers = {}

    def take(self, purpose, shape, dtype, live):
        """Return a ``shape`` buffer whose rows ``[live:]`` are zero.

        The caller must write rows ``[:live]`` before uploading it.
        """
        shape = tuple(int(axis) for axis in shape)
        dtype = np.dtype(dtype)
        live = max(0, min(int(live), shape[0] if shape else 0))
        key = (purpose, shape, dtype.str)
        entry = self._buffers.pop(key, None)
        if entry is None:
            buffer, dirty = np.zeros(shape, dtype=dtype), 0
        else:
            buffer, dirty = entry
            if dirty > live:
                buffer[live:dirty] = 0
        self._buffers[key] = (buffer, live)
        while len(self._buffers) > self._MAX_BUFFERS:
            self._buffers.pop(next(iter(self._buffers)))
        return buffer

    def clear(self):
        self._buffers.clear()


_SCRATCH = _PaddedScratch()
_LOOP_START_CACHE = np.zeros(0, dtype=np.int32)
_LOOP_TOTAL_CACHE = np.zeros(0, dtype=np.int32)


def _cached_loop_start(nt: int) -> np.ndarray:
    global _LOOP_START_CACHE
    if len(_LOOP_START_CACHE) < nt:
        cap = max(nt, int(nt * 1.25))
        _LOOP_START_CACHE = np.arange(0, cap * 3, 3, dtype=np.int32)
    return _LOOP_START_CACHE[:nt]


def _cached_loop_total(nt: int) -> np.ndarray:
    global _LOOP_TOTAL_CACHE
    if len(_LOOP_TOTAL_CACHE) < nt:
        cap = max(nt, int(nt * 1.25))
        _LOOP_TOTAL_CACHE = np.full(cap, 3, dtype=np.int32)
    return _LOOP_TOTAL_CACHE[:nt]


def publish_attribute(data, spec, values, *, live_count=None):
    """Create/update one Blender attribute with strict type/domain alignment."""
    attributes = getattr(data, "attributes", None)
    if attributes is None:
        raise TypeError("output datablock does not support attributes")
    values = np.asarray(values)
    count = len(values) if live_count is None else int(live_count)
    normalized = validate_attribute_values(spec, values, count)
    total = len(getattr(data, "vertices", getattr(data, "points", ())))
    if total < count:
        raise ValueError(
            f"{spec.blender_name} has {count} values for {total} output points")
    attr = attributes.get(spec.blender_name)
    if attr is not None and (
            str(getattr(attr, "data_type", "")) != spec.data_type
            or str(getattr(attr, "domain", "")) != spec.domain):
        attributes.remove(attr)
        attr = None
    if attr is None:
        attr = attributes.new(
            name=spec.blender_name, type=spec.data_type, domain=spec.domain)
    target_shape = ((total,) if spec.components == 1 else
                    (total, spec.components))
    padded = _SCRATCH.take(
        ("attribute", spec.blender_name), target_shape, spec.numpy_dtype, count)
    if count:
        padded[:count] = normalized
    flat = padded.ravel()
    if spec.data_type == "INT":
        flat = _rna_int_buffer(flat)
    attr.data.foreach_set(_attribute_property(spec.data_type), flat)
    return attr


def _canonical_attribute_key(mode):
    key = str(mode or "").lower()
    return key if key in ATTRIBUTE_SPECS else None


def _merge_selected_attribute(attributes, mode, values):
    result = {
        str(key).lower(): np.asarray(value)
        for key, value in attributes.items()
        if str(key).lower() in ATTRIBUTE_SPECS
    }
    key = _canonical_attribute_key(mode)
    if values is not None:
        if key is None:
            result[_VISUALIZATION_VALUE_KEY] = np.asarray(values)
        elif key not in result:
            result[key] = np.asarray(values)
    return result


def _selected_attribute_values(attributes, mode):
    key = _canonical_attribute_key(mode)
    if key is None:
        key = _VISUALIZATION_VALUE_KEY
    return attributes.get(key)


def _phase3_attribute_map(values):
    return _merge_selected_attribute(values, None, None)

_STRUCTURAL_REPLACEMENTS = Counter()
_COST_PHASES = (
    "live_adaptation", "cache_adaptation",
    "output_preparation", "output_publication",
)
_COST_EVENTS = (
    "invocations", "host_frame_acquisitions", "device_readbacks",
    "surface_extractions", "synchronizations", "blender_id_creations",
    "blender_id_removals", "depsgraph_updates", "relation_changes",
    "structural_replacements", "datablock_replacements",
)
_PHASE_COSTS = {phase: Counter() for phase in _COST_PHASES}
_ACTIVE_COST_PHASE = ContextVar("fluidsim_output_cost_phase", default=None)
bpy = sys.modules.get("bpy")


def output_cost_counts(*, reset=False):
    """Return stable, separately measurable Output Publication phase costs."""
    counts = {
        phase: {event: int(_PHASE_COSTS[phase][event])
                for event in _COST_EVENTS}
        for phase in _COST_PHASES
    }
    if reset:
        for counter in _PHASE_COSTS.values():
            counter.clear()
    return counts


def _record_cost(event, amount=1, *, phase=None):
    phase = phase or _ACTIVE_COST_PHASE.get()
    if phase in _PHASE_COSTS and amount:
        _PHASE_COSTS[phase][event] += int(amount)


def _host_output_counts():
    from ..sim.frame_output import host_output_operation_counts
    return host_output_operation_counts()


def _cost_phase(phase):
    def decorate(function):
        @wraps(function)
        def measured(*args, **kwargs):
            token = _ACTIVE_COST_PHASE.set(phase)
            before = _host_output_counts() if phase == "live_adaptation" else None
            _record_cost("invocations")
            try:
                return function(*args, **kwargs)
            finally:
                if before is not None:
                    after = _host_output_counts()
                    _record_cost(
                        "device_readbacks",
                        after["device_readbacks"] - before["device_readbacks"])
                    _record_cost(
                        "surface_extractions",
                        after["surface_extractions"]
                        - before["surface_extractions"])
                _ACTIVE_COST_PHASE.reset(token)
        return measured
    return decorate


def _new_blender_id(factory, *args, **kwargs):
    _record_cost("blender_id_creations")
    return factory(*args, **kwargs)


def _remove_blender_id(collection, datablock, *args, **kwargs):
    _record_cost("blender_id_removals")
    return collection.remove(datablock, *args, **kwargs)


def _link_relation(linker, datablock):
    _record_cost("relation_changes")
    return linker.link(datablock)


def _replace_datablock(obj, datablock):
    _record_cost("datablock_replacements")
    obj.data = datablock


def _ensure_material(ensure, *args):
    """Count IDs created inside the imported materials owner."""
    try:
        before = len(bpy.data.materials)
    except (AttributeError, TypeError):
        before = None
    result = ensure(*args)
    if before is not None:
        _record_cost("blender_id_creations", max(
            0, len(bpy.data.materials) - before))
    return result


def _require_bpy():
    """Load Blender's API only for datablock and overlay operations."""
    global bpy
    if bpy is None:
        try:
            import bpy as blender_api
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Output publication requires Blender's Python runtime"
            ) from exc
        if not hasattr(blender_api, "data"):
            raise RuntimeError(
                "Output publication requires Blender's bpy module"
            )
        bpy = blender_api
    return bpy


# Output collection / objects


def _collection_in_tree(root, target):
    if root is target:
        return True
    return any(_collection_in_tree(child, target) for child in root.children)


def _domain_settings(scene):
    """The group owning the solver-scoped settings read in this module.

    ``surface_enabled``, ``whitewater_enabled`` and
    ``live_surface_publish_cadence`` are solver settings: post-migration the
    solver reads them from the domain object's ``fluidsim_domain``. They are
    read here beside genuinely scene-scoped display flags (``show_surface``,
    ``whitewater_output_mode``, the material pickers), which stay on
    ``scene.fluidsim`` -- hence two owners rather than one rebind.

    ``None`` without a designated domain; readers then take the disabled
    defaults, so nothing solver-backed is published.
    """
    return active_domain_settings(scene)


def _output_collection(scene):
    name = (getattr(scene.fluidsim, "output_collection_name", "")
            or "FluidSim Output")
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = _new_blender_id(bpy.data.collections.new, name)
    # Guided setup nests Outputs under a FluidSim owner collection. Do not
    # add a second direct scene link when it is already reachable in the tree.
    if not _collection_in_tree(scene.collection, coll):
        try:
            _link_relation(scene.collection.children, coll)
        except RuntimeError:
            pass
    return coll


OUTPUT_TAG = "fluidsim_output_kind"


def is_output_object(obj) -> bool:
    """Whether ``obj`` carries the add-on output tag (any output kind)."""
    try:
        return bool(obj.get(OUTPUT_TAG))
    except (AttributeError, TypeError):
        return False


def output_object(scene, kind, *, ensure=True):
    """Resolve an add-on-owned output by tag inside its output collection.

    Never claim a global object merely because its name matches. Saved files
    from older versions are adopted only when the exact legacy-named object is
    already linked to the configured output collection. ``ensure=False`` is a
    read-only lookup: no collection creation/linking or legacy tag adoption.
    """
    if ensure:
        coll = _output_collection(scene)
    else:
        # UI/status reads must not create/link collections or adopt legacy IDs.
        name = getattr(scene.fluidsim, "output_collection_name", "") or "FluidSim Output"
        coll = bpy.data.collections.get(name)
        if coll is None:
            return None
    for obj in coll.objects:
        try:
            if obj.get(OUTPUT_TAG) == kind:
                return obj
        except AttributeError:
            pass
    legacy = bpy.data.objects.get(kind)
    if legacy is not None and legacy.name in {obj.name for obj in coll.objects}:
        if ensure:
            try:
                legacy[OUTPUT_TAG] = kind
            except (AttributeError, TypeError):
                pass
        return legacy
    return None


def _remove_output_object(obj):
    data = getattr(obj, "data", None)
    _remove_blender_id(bpy.data.objects, obj, do_unlink=True)
    if data is not None and data.users == 0:
        if isinstance(data, bpy.types.Mesh):
            _remove_blender_id(bpy.data.meshes, data)
        elif (hasattr(bpy.data, "pointclouds")
              and isinstance(data, bpy.types.PointCloud)):
            _remove_blender_id(bpy.data.pointclouds, data)


def _ensure_object(scene, name, data_factory, expected_type):
    """Get/create one tagged, correctly-typed add-on output object."""
    obj = output_object(scene, name)
    if obj is not None and obj.type != expected_type:
        # Tagged/adopted objects are add-on owned, so a type mismatch is safe
        # to recreate. Untagged same-named user objects are never selected.
        _remove_output_object(obj)
        obj = None
    if obj is None:
        obj = _new_blender_id(bpy.data.objects.new, name, data_factory())
        obj[OUTPUT_TAG] = name
        if expected_type == "POINTCLOUD":
            obj[POINT_COUNT_TAG] = 0
        _link_relation(_output_collection(scene).objects, obj)
    return obj


def _values_to_colors(values):
    values = np.asarray(values, dtype=np.float32)
    if len(values) == 0:
        return np.zeros((0, 4), dtype=np.float32)
    if values.ndim == 2 and values.shape[1] in {3, 4}:
        colors = np.nan_to_num(values, nan=0.0, posinf=1.0, neginf=0.0)
        colors = np.clip(colors, 0.0, 1.0)
        if colors.shape[1] == 3:
            colors = np.column_stack((
                colors, np.ones(len(colors), dtype=np.float32)))
        return np.ascontiguousarray(colors, dtype=np.float32)
    finite = np.isfinite(values)
    if not finite.any():
        t = np.zeros(len(values), dtype=np.float32)
    else:
        finite_values = values[finite]
        step = max(1, int(np.ceil(len(finite_values) / 50_000)))
        range_sample = finite_values[::step]
        lo = float(np.percentile(range_sample, 5.0))
        hi = float(np.percentile(range_sample, 95.0))
        if hi <= lo + 1.0e-8:
            t = np.full(len(values), 0.5, dtype=np.float32)
        else:
            t = np.clip((values - lo) / (hi - lo), 0.0, 1.0)
            t[~finite] = 0.0
    stops = np.asarray([
        (0.05, 0.12, 0.95, 1.0),
        (0.0, 0.80, 1.0, 1.0),
        (0.10, 0.85, 0.20, 1.0),
        (1.0, 0.85, 0.05, 1.0),
        (1.0, 0.05, 0.02, 1.0),
    ], dtype=np.float32)
    x = t * (len(stops) - 1)
    i = np.clip(np.floor(x).astype(np.int32), 0, len(stops) - 2)
    f = (x - i).reshape(-1, 1)
    return stops[i] * (1.0 - f) + stops[i + 1] * f


# Must equal surface_attribute_transfer.MAX_SURFACE_ATTRIBUTE_SAMPLES: the
# device lookup decimates the live particles with the same stride.
_DISPLAY_MAX_SAMPLES = 120_000


def _display_sample_step(sample_count):
    if sample_count > _DISPLAY_MAX_SAMPLES:
        return int(np.ceil(sample_count / _DISPLAY_MAX_SAMPLES))
    return 1


def _values_at_nearest(nearest, sample_values):
    """Apply a device nearest map exactly as ``_nearest_values`` fills it."""
    sample_values = np.asarray(sample_values, dtype=np.float32)
    nearest = np.asarray(nearest)
    out = np.empty((len(nearest), *sample_values.shape[1:]), dtype=np.float32)
    step = _display_sample_step(len(sample_values))
    out[...] = np.nanmean(sample_values[::step], axis=0)
    hit = nearest >= 0
    out[hit] = sample_values[nearest[hit]]
    return out


def _device_nearest(host, verts, positions, values):
    """GPU nearest map for ``_surface_values``, or None to use the CPU path."""
    lookup = getattr(host, "surface_display_nearest", None)
    if (lookup is None or not len(verts) or not len(positions)
            or len(values) != len(positions)
            or not np.isfinite(verts).all()
            or not np.isfinite(positions).all()):
        return None
    nearest = lookup(verts)
    if nearest is None or len(nearest) != len(verts):
        return None
    if nearest.max(initial=-1) >= len(positions):
        raise RuntimeError("device nearest map is outside the live particles")
    return nearest


def _nearest_values(points, sample_points, sample_values, cell_size):
    points = np.asarray(points, dtype=np.float32)
    sample_points = np.asarray(sample_points, dtype=np.float32)
    sample_values = np.asarray(sample_values, dtype=np.float32)
    value_shape = tuple(sample_values.shape[1:])
    if len(points) == 0:
        return np.zeros((0, *value_shape), dtype=np.float32)
    if len(sample_points) == 0:
        return np.zeros((len(points), *value_shape), dtype=np.float32)
    # Cap CPU-side lookup work for interactive attribute debugging.
    step = _display_sample_step(len(sample_points))
    sample_points = sample_points[::step]
    sample_values = sample_values[::step]

    # Sort sample cells once. Collision-free linear int64 keys make the
    # batched searchsorted lookup substantially faster than structured rows.
    cell_size = max(float(cell_size), 1.0e-5)
    sample_keys = np.floor(sample_points / cell_size).astype(np.int64)
    point_keys = np.floor(points / cell_size).astype(np.int64)
    key_min = np.minimum(
        sample_keys.min(axis=0), point_keys.min(axis=0) - 1)
    key_max = np.maximum(
        sample_keys.max(axis=0), point_keys.max(axis=0) + 1)
    key_dims = key_max - key_min + 1
    stride_y = int(key_dims[2])
    stride_x = int(key_dims[1]) * stride_y
    if int(key_dims[0]) * stride_x > np.iinfo(np.int64).max:
        raise ValueError("attribute lookup grid coordinate range is too large")

    def linear_keys(keys):
        shifted = keys - key_min
        return (shifted[..., 0] * stride_x
                + shifted[..., 1] * stride_y + shifted[..., 2])

    sample_linear = linear_keys(sample_keys)
    sample_order = np.argsort(sample_linear, kind="stable")
    unique_keys, sample_starts, sample_counts = np.unique(
        sample_linear[sample_order], return_index=True, return_counts=True)

    default = np.nanmean(sample_values, axis=0)
    out = np.empty((len(points), *value_shape), dtype=np.float32)
    out[...] = default
    offsets = np.asarray([
        (dx, dy, dz) for dx in range(-1, 2)
        for dy in range(-1, 2) for dz in range(-1, 2)
    ], dtype=np.int64)
    max_distance_pairs = 2_000_000
    query_start = 0
    query_batch = 4096
    while query_start < len(points):
        query_end = min(query_start + query_batch, len(points))
        target_keys = (
            point_keys[query_start:query_end, None, :] + offsets[None, :, :]
        ).reshape(-1, 3)
        target_linear = linear_keys(target_keys)
        bucket_ids = np.searchsorted(unique_keys, target_linear)
        valid = bucket_ids < len(unique_keys)
        valid_indices = np.flatnonzero(valid)
        valid[valid_indices] = (
            unique_keys[bucket_ids[valid_indices]]
            == target_linear[valid_indices])
        if not valid.any():
            query_start = query_end
            query_batch = 4096
            continue

        bucket_ids = bucket_ids[valid]
        target_queries = np.repeat(
            np.arange(query_end - query_start, dtype=np.intp), len(offsets)
        )[valid]
        target_counts = sample_counts[bucket_ids].astype(np.intp, copy=False)
        pair_count = int(target_counts.sum())
        if pair_count > max_distance_pairs and query_end - query_start > 1:
            query_batch = max(1, int(
                (query_end - query_start) * max_distance_pairs / pair_count))
            continue

        target_offsets = np.cumsum(target_counts) - target_counts
        repeated_targets = np.repeat(
            np.arange(len(bucket_ids), dtype=np.intp), target_counts)
        within_bucket = (
            np.arange(pair_count, dtype=np.intp)
            - np.repeat(target_offsets, target_counts))
        candidate_sorted = (
            sample_starts[bucket_ids[repeated_targets]] + within_bucket)
        candidate_indices = sample_order[candidate_sorted]
        query_indices = np.repeat(target_queries, target_counts)
        delta = (
            points[query_start + query_indices]
            - sample_points[candidate_indices])
        distances = np.einsum("ij,ij->i", delta, delta)
        best_distances = np.full(
            query_end - query_start, np.inf, dtype=np.float32)
        np.minimum.at(best_distances, query_indices, distances)
        winners = distances == best_distances[query_indices]
        out[query_start + query_indices[winners]] = sample_values[
            candidate_indices[winners]]
        query_start = query_end
        query_batch = 4096
    return out


def _write_mesh_colors(mesh, tris, vertex_colors):
    if vertex_colors is None or len(vertex_colors) == 0:
        return
    if not hasattr(mesh, "color_attributes"):
        return
    colors = np.asarray(vertex_colors, dtype=np.float32)
    attr = mesh.color_attributes.get(COLOR_ATTR)
    if len(tris) == 0:
        if attr is None:
            attr = mesh.color_attributes.new(
                name=COLOR_ATTR, type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", colors.ravel())
    else:
        loop_colors = colors[np.asarray(tris, dtype=np.int32).ravel()]
        if attr is None:
            attr = mesh.color_attributes.new(
                name=COLOR_ATTR, type="FLOAT_COLOR", domain="CORNER")
        attr.data.foreach_set("color", loop_colors.ravel())
    try:
        mesh.color_attributes.active_color = attr
    except Exception:
        pass


def _set_point_radius(obj, radius):
    """Set the display radius on the live points, leaving padding parked."""
    data = getattr(obj, "data", None)
    attributes = getattr(data, "attributes", None)
    if attributes is None:
        return
    rad_attr = attributes.get("radius")
    if rad_attr is None:
        return
    capacity = len(rad_attr.data)
    if not capacity:
        return
    values = np.zeros(capacity, dtype=np.float32)
    values[:live_point_count(obj)] = radius
    rad_attr.data.foreach_set("value", values)
    if hasattr(data, "update_tag"):
        data.update_tag()


def _remove_managed_attributes(data):
    attributes = getattr(data, "attributes", None)
    if attributes is None:
        return
    for attr in tuple(attributes):
        if attr.name in _MANAGED_ATTRIBUTE_NAMES:
            attributes.remove(attr)


def _swap_mesh(obj, verts, tris, colors=None, attributes=None):
    """Replace an object's mesh and publish aligned render attributes."""
    previous = getattr(obj, "data", None)
    old = previous if obj.type == "MESH" else None
    reuse = (old is not None and getattr(old, "users", 1) == 1
             and hasattr(old, "clear_geometry"))
    if reuse:
        _remove_managed_attributes(old)
        mesh = old
        mesh.clear_geometry()
    else:
        mesh = _new_blender_id(bpy.data.meshes.new, obj.name)
    if not (isinstance(verts, np.ndarray) and verts.dtype == np.float32
            and verts.flags.c_contiguous):
        verts = np.ascontiguousarray(verts, dtype=np.float32)
    if not (isinstance(tris, np.ndarray) and tris.dtype == np.int32
            and tris.flags.c_contiguous):
        tris = np.ascontiguousarray(tris, dtype=np.int32)
    nv = len(verts)
    nt = len(tris)
    if nt and (tris.min() < 0 or tris.max() >= nv):
        raise ValueError("surface triangle index is outside the vertex range")
    if nv:
        mesh.vertices.add(nv)
        positions = builtin_array(mesh, "position", nv)
        if positions is None:
            mesh.vertices.foreach_set("co", verts.ravel())
        else:
            positions.foreach_set("vector", verts.ravel())
    if nt:
        mesh.loops.add(nt * 3)
        corners = builtin_array(mesh, ".corner_vert", nt * 3)
        if corners is None:
            mesh.loops.foreach_set(
                "vertex_index", _rna_int_buffer(tris.ravel(), unsigned=True))
        else:
            # A C int buffer is copied as a block; per-loop vertex_index is not.
            corners.foreach_set("value", _rna_int_buffer(tris.ravel()))
        mesh.polygons.add(nt)
        mesh.polygons.foreach_set(
            "loop_start", _rna_int_buffer(
                _cached_loop_start(nt), unsigned=True))
        if corners is None:
            # Real meshes derive loop_total from the loop_start offsets.
            mesh.polygons.foreach_set(
                "loop_total", _rna_int_buffer(
                    _cached_loop_total(nt), unsigned=True))
        mesh.shade_smooth()
    if nv:
        _write_mesh_colors(mesh, tris, colors)
    for key, values in _phase3_attribute_map(attributes or {}).items():
        publish_attribute(mesh, ATTRIBUTE_SPECS[key], values, live_count=nv)
    mesh.update()
    if not reuse:
        mats = [m for m in getattr(previous, "materials", ())]
        _replace_datablock(obj, mesh)
        for material in mats:
            obj.data.materials.append(material)
        if previous is not None and previous.users == 0:
            if isinstance(previous, bpy.types.Mesh):
                _remove_blender_id(bpy.data.meshes, previous)
            elif (hasattr(bpy.data, "pointclouds")
                  and isinstance(previous, bpy.types.PointCloud)):
                _remove_blender_id(bpy.data.pointclouds, previous)


def _supports_pointcloud():
    return hasattr(bpy.data, "pointclouds")


def _new_prewarmed_pointcloud(name, attribute_keys=()):
    """Build a point cloud with its attribute schema and headroom already in
    place, entirely before it is attached to an object.

    ``_needs_realloc`` forces a detach/reattach the first time a point cloud
    is written to if it has no "position"/"radius" attributes or its capacity
    is 0 -- both true of a bare ``pointclouds.new()``. Doing that work here,
    on a still-detached cloud, means the first live write after
    ``ensure_outputs`` can just ``foreach_set`` into existing slots instead of
    reallocating from inside ``frame_change_post`` (see ensure_outputs).
    """
    pc = _new_blender_id(bpy.data.pointclouds.new, name)
    pc.resize(_MIN_POINT_CAPACITY)
    _ensure_point_attributes(pc, wants_color=False, attribute_keys=attribute_keys)
    return pc


def _ensure_point_object(scene, name, attribute_keys=()):
    """Get/create a point output object, native point cloud where available."""
    if _supports_pointcloud():
        return _ensure_object(
            scene, name, lambda: _new_prewarmed_pointcloud(
                name, attribute_keys), "POINTCLOUD")
    return _ensure_object(
        scene, name,
        lambda: _new_blender_id(bpy.data.meshes.new, name), "MESH")


def _point_capacity_for(point_count):
    return max(_MIN_POINT_CAPACITY,
               int(point_count * _POINT_CAPACITY_HEADROOM)
               + _POINT_CAPACITY_PAD)


def live_point_count(obj):
    """Live point count of an output object.

    Its datablock is padded (see ``_swap_points``), so ``len(data.points)``
    is the capacity, not the count. Falls back to the datablock length for
    mesh outputs and for clouds written before the tag existed.
    """
    if obj is None:
        return 0
    count = obj.get(POINT_COUNT_TAG) if hasattr(obj, "get") else None
    if count is not None:
        return int(count)
    data = getattr(obj, "data", None)
    for name in ("points", "vertices"):
        elements = getattr(data, name, None)
        if elements is not None:
            return len(elements)
    return 0


def _expected_point_schema(wants_color, attribute_keys):
    expected = {"position": ("FLOAT_VECTOR", "POINT"),
                "radius": ("FLOAT", "POINT")}
    if wants_color:
        expected[COLOR_ATTR] = ("FLOAT_COLOR", "POINT")
    for key in attribute_keys:
        spec = ATTRIBUTE_SPECS[key]
        expected[spec.blender_name] = (spec.data_type, spec.domain)
    return expected


def _point_replacement_reason(pc, point_count, wants_color, attribute_keys=()):
    """Classify detached-cloud fallback, including managed schema drift."""
    if (pc is None or getattr(pc, "users", 1) != 1
            or not hasattr(pc, "resize")):
        return "ownership"
    if (_CAPACITY_HOLDS and point_count == 0
            and pc.attributes.get(COLOR_ATTR) is not None):
        # An empty frame has no colours to write; under a hold it keeps the
        # colour schema (zero-filled) rather than replacing the datablock.
        wants_color = True
    expected = _expected_point_schema(wants_color, attribute_keys)
    for name, (data_type, domain) in expected.items():
        attr = pc.attributes.get(name)
        if (attr is None or str(getattr(attr, "data_type", "")) != data_type
                or str(getattr(attr, "domain", "")) != domain):
            return "schema"
    expected_managed = set(expected) & _MANAGED_ATTRIBUTE_NAMES
    existing_managed = {
        attr.name for attr in pc.attributes
        if attr.name in _MANAGED_ATTRIBUTE_NAMES
    }
    if existing_managed != expected_managed:
        return "schema"
    capacity = len(pc.points)
    if point_count > capacity:
        return "growth"
    if (not _CAPACITY_HOLDS and point_count * 2 < capacity
            and _point_capacity_for(point_count) < capacity):
        return "shrink"
    return None


@contextmanager
def hold_point_capacity():
    """Keep every point cloud's datablock while the block runs (no shrink).

    Blender's USD exporter writes per-frame samples for a point cloud only
    while the same datablock is rewritten; a replacement becomes a separate
    prim. Growth and schema drift still replace: pair this with
    :func:`reserve_point_capacity` for the range's largest frame.
    """
    global _CAPACITY_HOLDS
    _CAPACITY_HOLDS += 1
    try:
        yield
    finally:
        _CAPACITY_HOLDS -= 1


def reserve_point_capacity(obj, point_count):
    """Grow a point-cloud output so ``point_count`` points publish in place.

    Replaces the datablock once, keeping its attribute schema (and so its
    materials), when the current capacity is too small; the new cloud holds
    zero-radius padding until the next published frame. Returns whether the
    datablock was replaced. Non-point-cloud outputs are left alone.
    """
    pc = getattr(obj, "data", None)
    if getattr(obj, "type", None) != "POINTCLOUD" or pc is None:
        return False
    point_count = int(point_count)
    if point_count <= len(pc.points):
        return False
    colors = (np.zeros((point_count, 4), dtype=np.float32)
              if pc.attributes.get(COLOR_ATTR) is not None else None)
    _swap_points(
        obj, np.zeros((point_count, 3), dtype=np.float32), 0.0, colors,
        reuse_datablock=False)
    # Placeholders only: nothing is live until the next frame publishes.
    obj[POINT_COUNT_TAG] = 0
    return True


def _needs_realloc(pc, point_count, wants_color, attribute_keys=()):
    return _point_replacement_reason(
        pc, point_count, wants_color, attribute_keys) is not None


def structural_replacement_counts(*, reset=False):
    """Return separately counted point-cloud structural replacements."""
    counts = {
        name: int(_STRUCTURAL_REPLACEMENTS[name])
        for name in ("growth", "shrink", "schema", "ownership", "forced")
    }
    if reset:
        _STRUCTURAL_REPLACEMENTS.clear()
    return counts


def _ensure_point_attributes(pc, wants_color, attribute_keys=()):
    """Create complete schema on a detached point cloud only."""
    if pc.attributes.get("position") is None:
        pc.attributes.new("position", "FLOAT_VECTOR", "POINT")
    if pc.attributes.get("radius") is None:
        pc.attributes.new("radius", "FLOAT", "POINT")
    if wants_color and pc.attributes.get(COLOR_ATTR) is None:
        attr = pc.attributes.new(COLOR_ATTR, "FLOAT_COLOR", "POINT")
        try:
            pc.attributes.active = attr
        except Exception:
            pass
    for key in attribute_keys:
        spec = ATTRIBUTE_SPECS[key]
        existing = pc.attributes.get(spec.blender_name)
        if existing is None:
            pc.attributes.new(
                spec.blender_name, spec.data_type, spec.domain)


def _swap_points(
        obj, positions, radius, colors=None, attributes=None, *,
        reuse_datablock=True):
    """Bulk-update a padded point cloud without attached schema mutation."""
    previous = getattr(obj, "data", None)
    pc_old = previous if obj.type == "POINTCLOUD" else None
    positions = np.asarray(positions, dtype=np.float32).reshape((-1, 3))
    n = len(positions)
    wants_color = colors is not None and len(colors) != 0
    if attributes is None and pc_old is not None:
        preserved = {}
        for key, spec in ATTRIBUTE_SPECS.items():
            if pc_old.attributes.get(spec.blender_name) is not None:
                shape = (n,) if spec.components == 1 else (n, spec.components)
                preserved[key] = np.zeros(shape, dtype=spec.numpy_dtype)
        attribute_values = preserved
    else:
        attribute_values = _phase3_attribute_map(attributes or {})
    attribute_keys = tuple(
        key for key in ATTRIBUTE_SPECS if key in attribute_values)
    reason = ("forced" if reuse_datablock is False else
              _point_replacement_reason(
                  pc_old, n, wants_color, attribute_keys))
    realloc = reason is not None
    if realloc:
        _STRUCTURAL_REPLACEMENTS[reason] += 1
        _record_cost("structural_replacements")
        pc = _new_blender_id(bpy.data.pointclouds.new, obj.name)
        pc.resize(_point_capacity_for(n))
        _ensure_point_attributes(
            pc, wants_color, attribute_keys=attribute_keys)
    else:
        pc = pc_old
    capacity = len(pc.points)

    coords = _SCRATCH.take("position", (capacity, 3), np.float32, n)
    radii = _SCRATCH.take("radius", (capacity,), np.float32, n)
    if n:
        coords[:n] = positions
        radii[:n] = radius
    pc.attributes["position"].data.foreach_set("vector", coords.ravel())
    pc.attributes["radius"].data.foreach_set("value", radii)
    color_attr = pc.attributes.get(COLOR_ATTR)
    if color_attr is not None:
        color_live = n if wants_color else 0
        channels = _SCRATCH.take("color", (capacity, 4), np.float32, color_live)
        if wants_color:
            channels[:n] = np.asarray(colors, dtype=np.float32)
        color_attr.data.foreach_set("color", channels.ravel())
    for key in attribute_keys:
        publish_attribute(
            pc, ATTRIBUTE_SPECS[key], attribute_values[key], live_count=n)
    obj[POINT_COUNT_TAG] = n
    pc.update_tag()
    if realloc:
        _install_point_datablock(obj, pc, previous)


def _install_point_datablock(obj, cloud, previous):
    mats = list(getattr(previous, "materials", ()))
    _replace_datablock(obj, cloud)
    for material in mats:
        cloud.materials.append(material)
    if previous is not None and previous.users == 0:
        if isinstance(previous, bpy.types.Mesh):
            _remove_blender_id(bpy.data.meshes, previous)
        elif (hasattr(bpy.data, "pointclouds")
              and isinstance(previous, bpy.types.PointCloud)):
            _remove_blender_id(bpy.data.pointclouds, previous)


def _swap_vertex_cloud(obj, positions, colors=None, attributes=None):
    _swap_mesh(
        obj, positions, np.zeros((0, 3), dtype=np.int32), colors, attributes)


def _particle_values(solver, mode, positions, velocities=None, indices=None,
                     host=None, stride=1):
    """Selected per-particle display values.

    With a HostFrame, ``stride`` decimates on the device so Display Fraction
    reads back only the shown rows; ``indices`` subsets a full host read.
    """
    if mode == "NONE":
        return None
    if mode == "HEIGHT":
        return positions[:, 2]
    stride = max(1, int(stride))
    if mode == "SPEED":
        if velocities is None:
            if host is not None:
                velocities = host.velocities_strided(stride)
            else:
                velocities = solver.particle_velocities()[::stride]
            if indices is not None:
                velocities = velocities[indices]
        return np.linalg.norm(velocities, axis=1)
    if mode == "COLOR":
        values = (host.particle_attr("color", stride=stride) if host is not None else
                  solver.particles.attr("color").numpy()[
                      :solver.particles.host_count:stride])
        return values[indices] if indices is not None else values
    name = mode.lower()
    if name in {"age", "life", "temperature", "viscosity", "density"}:
        vals = (host.particle_attr(name, stride=stride) if host is not None else
                solver.particles.attr(name).numpy()[
                    :solver.particles.host_count:stride])
        return vals[indices] if indices is not None else vals
    return None


def _whitewater_values(solver, mode, positions, host=None, stride=1):
    if mode == "NONE":
        return None
    n = len(positions)
    stride = max(1, int(stride))
    if mode == "HEIGHT":
        return positions[:, 2]
    if mode == "SPEED":
        vel = (host.whitewater_attr("velocity", stride=stride) if host is not None else
               solver.whitewater.velocity.numpy()[:n])
        return np.linalg.norm(vel, axis=1)
    if mode == "AGE":
        return (host.whitewater_attr("age", stride=stride) if host is not None else
                solver.whitewater.age.numpy()[:n])
    if mode == "LIFE":
        return (host.whitewater_attr("life", stride=stride) if host is not None else
                solver.whitewater.life.numpy()[:n])
    if mode == "TYPE":
        return (host.whitewater_attr("type", stride=stride) if host is not None else
                solver.whitewater.type.numpy()[:n])
    return None


def _surface_values(solver, mode, verts, host=None):
    if mode == "NONE":
        return None
    if mode == "HEIGHT":
        return verts[:, 2]
    pos = host.positions if host is not None else solver.particle_positions()
    vel = (host.velocities if host is not None and mode == "SPEED" else
           solver.particle_velocities() if mode == "SPEED" else None)
    values = _particle_values(solver, mode, pos, vel, host=host)
    if values is None:
        return None
    nearest = _device_nearest(host, verts, pos, values)
    if nearest is not None:
        return _values_at_nearest(nearest, values)
    return _nearest_values(verts, pos, values, solver.settings.voxel_size * 2.0)


def _cached_values(mode, positions, velocities=None):
    if mode == "NONE":
        return None
    if len(positions) == 0:
        return np.zeros(0, dtype=np.float32)
    if mode == "HEIGHT":
        return positions[:, 2]
    if mode == "SPEED" and velocities is not None and len(velocities) == len(positions):
        return np.linalg.norm(velocities, axis=1)
    return None


def _cached_named_values(
        frame_data,
        prefix,
        mode,
        positions,
        velocities=None,
        indices=None):
    values = _cached_values(mode, positions, velocities)
    if values is not None:
        return values
    key = f"{prefix}_{mode.lower()}"
    cached = frame_data.get(key)
    if cached is None:
        return None
    cached = np.asarray(cached, dtype=np.float32)
    if indices is not None and len(cached):
        cached = cached[indices]
    if len(cached) != len(positions):
        return None
    return cached


def _cache_array(frame_data, name, shape):
    value = frame_data.get(name)
    if value is None:
        return np.zeros(shape, dtype=np.float32)
    return np.asarray(value)




@dataclass(frozen=True)
class PublicationPayload:
    """Owned facts consumed by publication without solver/readback access."""

    voxel_size: float
    publish_surface: bool
    surface_visible: bool
    surface_attribute_mode: str
    surface_verts: np.ndarray
    surface_tris: np.ndarray
    surface_attributes: dict[str, np.ndarray]
    particles_visible: bool
    particle_attribute_mode: str
    particle_radius: float
    particles: np.ndarray
    particle_attributes: dict[str, np.ndarray]
    whitewater_visible: bool
    whitewater_output_mode: str
    whitewater_attribute_mode: str
    whitewater_radius: float
    whitewater: np.ndarray
    whitewater_attributes: dict[str, np.ndarray]
    viewport_surface: bool = False
    viewport_particles: bool = False
    retain_cache_geometry: bool = False
    # Families whose Blender datablocks were left as they are this frame: the
    # viewport hides them and the timeline is playing. They catch up when
    # playback stops, a render starts or the file is saved.
    deferred: frozenset = frozenset()
    # Liquid Preview only: an owned device snapshot of the particles (see
    # ``sim.frame_output.DevicePoints``) used instead of a host readback when
    # nothing else needs the positions on the CPU.
    device_particles: object = None
    # Live SURFACE playback only: an owned GPU-resident Marching Cubes triangle
    # stream (``sim.surface_mc.DeviceSurfaceMesh``) drawn directly in POST_VIEW
    # without CPU vertex/triangle readback or ``_swap_mesh``.
    device_surface: object = None


@dataclass(frozen=True)
class PublishedPoints:
    """Read-only hand-off of the last published points to draw layers.

    Publication records the arrays it already owns, by reference, so a draw
    layer (Liquid Preview) never asks the solver for a second readback and
    never touches ``bpy.data``. ``frame_id`` changes on every publication;
    consumers upload to the GPU only when it changes.
    """

    frame_id: int
    scene_frame: int | None
    scene_key: int | None
    positions: np.ndarray
    particle_radius: float
    whitewater: np.ndarray
    whitewater_types: np.ndarray | None
    whitewater_radius: float
    output_owner_key: tuple[int | None, str] | None = None
    particle_data_key: int | None = None
    # Device-resident particles (``DevicePoints``) when the preview draws
    # straight from GPU memory; ``positions`` is then empty.
    device_positions: object = None

    @property
    def particle_count(self) -> int:
        if self.device_positions is not None:
            return int(self.device_positions.count)
        return int(len(self.positions))

    def host_positions(self) -> np.ndarray:
        """Positions on the host, read back from the device only if needed."""
        if self.device_positions is not None:
            return self.device_positions.numpy()
        return self.positions

    @property
    def whitewater_count(self) -> int:
        return int(len(self.whitewater))


_PUBLISHED_FRAME_IDS = itertools.count(1)
_LATEST_PUBLISHED_POINTS: PublishedPoints | None = None
_LATEST_PUBLISHED_SURFACE = None
_EMPTY_POINTS = np.zeros((0, 3), dtype=np.float32)
_EMPTY_POINTS.flags.writeable = False


def _read_only_view(values, dtype):
    array = np.asarray(values, dtype=dtype)
    view = array.view()
    view.flags.writeable = False
    return view


def _preview_output_owner_key(scene):
    fs = getattr(scene, "fluidsim", None)
    domain = active_domain_object(scene)
    pointer = getattr(domain, "as_pointer", None)
    domain_key = int(pointer()) if callable(pointer) else id(domain) if domain is not None else None
    return domain_key, str(getattr(fs, "output_collection_name", "") or "FluidSim Output")


def _point_output_data_key(obj):
    data = getattr(obj, "data", None)
    if data is None:
        return None
    pointer = getattr(data, "as_pointer", None)
    return int(pointer()) if callable(pointer) else id(data)


def _record_published_points(
        scene, payload, *, preserve_preview_points=False, particle_output=None):
    """Remember the published point arrays for draw layers (no copy)."""
    global _LATEST_PUBLISHED_POINTS
    positions, particle_radius = _EMPTY_POINTS, 0.0
    device_positions = None
    if (payload.particles_visible or preserve_preview_points
            or getattr(getattr(scene, "fluidsim", None), "liquid_preview_enabled", False)):
        device_positions = getattr(payload, "device_particles", None)
        if device_positions is None or len(payload.particles):
            device_positions = None
            positions = _read_only_view(payload.particles, np.float32)
        particle_radius = float(payload.particle_radius)
    whitewater, whitewater_radius, types = _EMPTY_POINTS, 0.0, None
    if payload.whitewater_visible:
        whitewater = _read_only_view(payload.whitewater, np.float32)
        whitewater_radius = float(payload.whitewater_radius)
        raw_types = payload.whitewater_attributes.get("type")
        if raw_types is not None and len(raw_types) == len(whitewater):
            types = _read_only_view(raw_types, np.int32)
    pointer = getattr(scene, "as_pointer", None)
    frame = getattr(scene, "frame_current", None)
    if device_positions is not None:
        from .liquid_preview import gpu_source
        if gpu_source.backend_type() == "VULKAN":
            gpu_source.stage_vulkan_points(device_positions)
    _LATEST_PUBLISHED_POINTS = PublishedPoints(
        frame_id=next(_PUBLISHED_FRAME_IDS),
        scene_frame=int(frame) if isinstance(frame, (int, np.integer)) else None,
        scene_key=int(pointer()) if callable(pointer) else None,
        positions=positions,
        particle_radius=particle_radius,
        whitewater=whitewater,
        whitewater_types=types,
        whitewater_radius=whitewater_radius,
        output_owner_key=_preview_output_owner_key(scene),
        particle_data_key=_point_output_data_key(particle_output),
        device_positions=device_positions,
    )
    return _LATEST_PUBLISHED_POINTS


def latest_published_points() -> PublishedPoints | None:
    """Return the most recent published point record, or ``None``."""
    return _LATEST_PUBLISHED_POINTS


def latest_published_surface():
    """Return the most recent GPU surface mesh record, or ``None``."""
    return _LATEST_PUBLISHED_SURFACE


def latest_published_surface_for_scene(scene):
    """Return the active GPU surface record if it belongs to ``scene``."""
    record = _LATEST_PUBLISHED_SURFACE
    if record is None or scene is None:
        return None
    pointer = getattr(scene, "as_pointer", None)
    if record.scene_key is not None and callable(pointer):
        if record.scene_key != int(pointer()):
            return None
    return record


def clear_published_surface():
    """Forget the GPU surface mesh record (pause, mode change, or unload)."""
    global _LATEST_PUBLISHED_SURFACE
    _LATEST_PUBLISHED_SURFACE = None


def _record_published_surface(scene, payload):
    """Publish or clear the zero-copy GPU surface mesh record outside POST_VIEW."""
    global _LATEST_PUBLISHED_SURFACE
    device_surface = getattr(payload, "device_surface", None)
    if device_surface is None or getattr(device_surface, "n_corners", 0) <= 0:
        if _LATEST_PUBLISHED_SURFACE is not None:
            _LATEST_PUBLISHED_SURFACE = None
            try:
                from .liquid_preview import handler
                handler.sync_registration()
            except Exception:  # noqa: BLE001
                pass
        return None
    from .liquid_preview import gpu_source, handler
    from .liquid_preview.surface_gpu_renderer import PublishedSurfaceMesh

    if gpu_source.backend_type() == "VULKAN":
        if not gpu_source.stage_vulkan_points(device_surface):
            _LATEST_PUBLISHED_SURFACE = None
            return None
    pointer = getattr(scene, "as_pointer", None)
    fs = getattr(scene, "fluidsim", None)
    absorb = getattr(fs, "liquid_preview_absorption", (0.25, 0.6, 0.75))
    absorption = (float(absorb[0]), float(absorb[1]), float(absorb[2]))
    _LATEST_PUBLISHED_SURFACE = PublishedSurfaceMesh(
        frame_id=next(_PUBLISHED_FRAME_IDS),
        scene_key=int(pointer()) if callable(pointer) else None,
        device_mesh=device_surface,
        n_verts=int(device_surface.n_verts),
        n_tris=int(device_surface.n_tris),
        n_corners=int(device_surface.n_corners),
        absorption=absorption,
    )
    try:
        handler.sync_registration()
        handler.tag_redraw()
    except Exception:  # noqa: BLE001
        pass
    return _LATEST_PUBLISHED_SURFACE


def persist_preview_points_for_save(scene):
    """Save the already displayed liquid without a solver readback or per-frame ID work.

    Surface-only rendering keeps Liquid Preview's particles in RAM. Materialize
    that record at the save boundary into the existing owned particle output,
    which the load path can seed even while particle rendering stays disabled.
    """
    fs = getattr(scene, "fluidsim", None)
    record = latest_published_points()
    pointer = getattr(scene, "as_pointer", None)
    if (not getattr(fs, "liquid_preview_enabled", False) or record is None
            or not callable(pointer) or record.scene_key != int(pointer())
            or record.output_owner_key != _preview_output_owner_key(scene)):
        return False
    # Selected particle outputs were already published with their attributes.
    if getattr(fs, "show_particles", False):
        return False
    if record.particle_data_key is not None:
        obj = output_object(scene, PARTICLES_NAME, ensure=False)
        if (_point_output_data_key(obj) == record.particle_data_key
                and live_point_count(obj) == record.particle_count):
            return False
    if not record.particle_count:
        _clear_points(scene, PARTICLES_NAME)
        return True
    from . import materials
    from .liquid_display import apply_viewport

    positions = record.host_positions()
    obj = _ensure_point_object(scene, PARTICLES_NAME)
    if _supports_pointcloud():
        _swap_points(obj, positions, record.particle_radius)
    else:
        _swap_vertex_cloud(obj, positions)
    _ensure_material(materials.ensure_particle_material, scene, obj)
    _set_hidden(obj, True, viewport=False)
    apply_viewport(scene, deferred=False)
    return True


def seed_published_points_from_saved_outputs(scene):
    """Give Liquid Preview the points a file was saved with.

    The preview draws only a published record, and nothing is published until
    the first step, so a file that opens in Liquid Preview showed nothing
    before Play even though its saved Particles output holds the whole liquid.
    This publishes that saved cloud as the record. It never replaces a record
    a live step or a cache frame already published.
    """
    global _LATEST_PUBLISHED_POINTS
    pointer = getattr(scene, "as_pointer", None)
    current = _LATEST_PUBLISHED_POINTS
    if current is not None and current.output_owner_key == _preview_output_owner_key(scene) and (
            current.scene_key is None or not callable(pointer)
            or current.scene_key == pointer()):
        return None  # already published for this scene
    try:
        obj = output_object(scene, PARTICLES_NAME, ensure=False)
        count = live_point_count(obj) if obj is not None else 0
        attributes = getattr(getattr(obj, "data", None), "attributes", None)
        if not count or attributes is None or obj.type != "POINTCLOUD":
            return None
        position = attributes.get("position")
        if position is None or len(position.data) < count:
            return None
        coords = np.zeros(len(position.data) * 3, dtype=np.float32)
        position.data.foreach_get("vector", coords)
        positions = coords.reshape((-1, 3))[:count].copy()
        radius = 0.0
        radius_attr = attributes.get("radius")
        if radius_attr is not None and len(radius_attr.data):
            radii = np.zeros(len(radius_attr.data), dtype=np.float32)
            radius_attr.data.foreach_get("value", radii)
            radius = float(radii[0])
    except (AttributeError, KeyError, RuntimeError, TypeError, ValueError):
        return None
    frame = getattr(scene, "frame_current", None)
    _LATEST_PUBLISHED_POINTS = PublishedPoints(
        frame_id=next(_PUBLISHED_FRAME_IDS),
        scene_frame=int(frame) if isinstance(frame, (int, np.integer)) else None,
        scene_key=int(pointer()) if callable(pointer) else None,
        positions=_read_only_view(positions, np.float32),
        particle_radius=radius,
        whitewater=_EMPTY_POINTS,
        whitewater_types=None,
        whitewater_radius=0.0,
        output_owner_key=_preview_output_owner_key(scene),
        particle_data_key=_point_output_data_key(obj),
    )
    return _LATEST_PUBLISHED_POINTS


def clear_published_points():
    """Forget the published record (outputs removed or add-on unloading)."""
    global _LATEST_PUBLISHED_POINTS, _LATEST_PUBLISHED_SURFACE
    _LATEST_PUBLISHED_POINTS = None
    _LATEST_PUBLISHED_SURFACE = None


def _display_stride(fs):
    fraction = float(getattr(fs, "particle_display_fraction", 1.0))
    if not 0.0 < fraction < 1.0:
        return 1
    return max(1, int(round(1.0 / fraction)))


def _whitewater_display_stride(fs):
    fraction = float(getattr(fs, "whitewater_display_fraction", 1.0))
    if not 0.0 < fraction < 1.0:
        return 1
    return max(1, int(round(1.0 / fraction)))


class _AdmittedAttributeInventory:
    """Domain attribute toggles narrowed to what the running solver admitted.

    Attribute toggles are RESET-tier: a newly ticked channel (color, source_id,
    uid) is not allocated until the next reset, so asking the live frame for it
    raises and playback releases the session. Unticking still applies at once;
    ticking waits for the reset that allocates the channel. Settings the solver
    object does not carry (test doubles, older payloads) defer to the domain.
    """

    def __init__(self, authored, admitted):
        self._authored = authored
        self._admitted = admitted

    def __getattr__(self, name):
        value = getattr(self._authored, name)
        if self._admitted is not None and isinstance(value, bool) and value:
            return bool(getattr(self._admitted, name, value))
        return value


@_cost_phase("live_adaptation")
def prepare_live_payload(scene, host, publish_surface=True, *, defer_hidden=False):
    """Perform one live readback/adaptation stage from an acquired frame.

    With ``defer_hidden`` (timeline playing), render-only families that the
    viewport is not showing are neither read back nor published; the payload
    names them in ``deferred`` so publication leaves their datablocks alone.
    """
    fs = scene.fluidsim
    solver = host.solver
    ds = _domain_settings(scene)
    from .liquid_display import viewport_families
    viewport_surface, viewport_particles = viewport_families(
        scene, getattr(ds, "surface_enabled", False))
    inventory = _AdmittedAttributeInventory(ds, getattr(solver, "settings", None))
    step = _display_stride(fs)
    render_particles = fs.show_particles and not (defer_hidden and not viewport_particles)
    preview = bool(getattr(fs, "liquid_preview_enabled", False))
    device_particles = None
    if preview and not (render_particles or viewport_particles):
        # Only Liquid Preview needs the particles: keep them on the GPU.
        device_particles = _preview_device_positions(host, step)
    positions = (host.positions_strided(step)
                 if (render_particles or viewport_particles
                     or (preview and device_particles is None)) else
                 np.zeros((0, 3), dtype=np.float32))

    ww_step = _whitewater_display_stride(fs)
    whitewater = (host.whitewater_strided(ww_step)
                  if fs.show_whitewater and getattr(ds, "whitewater_enabled", False) else
                  np.zeros((0, 3), dtype=np.float32))
    whitewater_visible = bool(fs.show_whitewater and getattr(ds, "whitewater_enabled", False))
    whitewater_attributes = (
        host.output_attributes(inventory, "whitewater", stride=ww_step)
        if whitewater_visible else {})
    whitewater_key = _canonical_attribute_key(fs.whitewater_attribute_mode)
    whitewater_values = None
    if (whitewater_visible
            and (whitewater_key is None
                 or whitewater_key not in whitewater_attributes)):
        whitewater_values = _whitewater_values(
            solver, fs.whitewater_attribute_mode, whitewater, host=host,
            stride=ww_step)
    whitewater_attributes = _merge_selected_attribute(
        whitewater_attributes, fs.whitewater_attribute_mode,
        whitewater_values)
    whitewater_output_mode = str(
        getattr(fs, "whitewater_output_mode", "COMBINED"))
    if (whitewater_visible
            and whitewater_output_mode.upper() in {"SEPARATE", "BOTH"}
            and "type" not in whitewater_attributes):
        whitewater_attributes["type"] = host.whitewater_attribute(
            "type", stride=ww_step)

    surface_deferred = bool(
        defer_hidden and not viewport_surface and fs.show_surface
        and getattr(ds, "surface_enabled", False))
    device_surface = None
    if (defer_hidden and publish_surface and viewport_surface
            and not surface_deferred
            and getattr(ds, "surface_enabled", False)
            and str(getattr(fs, "surface_attribute_mode", "NONE")).upper() == "NONE"):
        device_surface = _live_device_surface(solver)
        if device_surface is not None:
            surface_deferred = True
    if (publish_surface and not surface_deferred
            and (fs.show_surface or viewport_surface)
            and getattr(ds, "surface_enabled", False)):
        verts, tris = host.surface_mesh
        surface_attributes = host.output_attributes(
            inventory, "surface", positions=verts)
        surface_key = _canonical_attribute_key(fs.surface_attribute_mode)
        surface_values = None
        if surface_key is None or surface_key not in surface_attributes:
            surface_values = _surface_values(
                solver, fs.surface_attribute_mode, verts, host=host)
        surface_attributes = _merge_selected_attribute(
            surface_attributes, fs.surface_attribute_mode, surface_values)
    else:
        verts = np.zeros((0, 3), dtype=np.float32)
        tris = np.zeros((0, 3), dtype=np.int32)
        surface_attributes = {}
    if viewport_surface and publish_surface and not len(verts) and device_surface is None:
        viewport_particles = True
        if not len(positions):
            positions = host.positions_strided(step)
    # Resolve the actual geometry first: an empty extracted surface can need
    # particles even when both authored render flags are off. Their attributes
    # must follow that viewport need, without enabling particle rendering.
    particles_deferred = bool(
        defer_hidden and not viewport_particles and fs.show_particles)
    publish_particles = (fs.show_particles or viewport_particles) and not particles_deferred
    particle_attributes = (
        host.output_attributes(inventory, "particles", stride=step)
        if publish_particles else {})
    particle_key = _canonical_attribute_key(fs.particle_attribute_mode)
    particle_values = None
    if (publish_particles
            and (particle_key is None
                 or particle_key not in particle_attributes)):
        particle_values = _particle_values(
            solver, fs.particle_attribute_mode, positions, host=host,
            stride=step)
    particle_attributes = _merge_selected_attribute(
        particle_attributes, fs.particle_attribute_mode, particle_values)

    voxel_size = float(solver.settings.voxel_size)
    policies = {p.name: p for p in output_family_policy(scene, voxel_size=voxel_size)}
    return PublicationPayload(
        voxel_size=voxel_size,
        publish_surface=publish_surface,
        surface_visible=bool(fs.show_surface and getattr(ds, "surface_enabled", False)),
        viewport_surface=viewport_surface,
        viewport_particles=viewport_particles,
        surface_attribute_mode=str(fs.surface_attribute_mode),
        surface_verts=np.asarray(verts, dtype=np.float32),
        surface_tris=np.asarray(tris, dtype=np.int32),
        surface_attributes=surface_attributes,
        particles_visible=bool(fs.show_particles),
        particle_attribute_mode=str(fs.particle_attribute_mode),
        particle_radius=policies[PARTICLES_NAME].radius,
        particles=np.asarray(positions, dtype=np.float32),
        particle_attributes=particle_attributes,
        whitewater_visible=whitewater_visible,
        whitewater_output_mode=whitewater_output_mode,
        whitewater_attribute_mode=str(fs.whitewater_attribute_mode),
        whitewater_radius=policies[WHITEWATER_NAME].radius,
        whitewater=np.asarray(whitewater, dtype=np.float32),
        whitewater_attributes=whitewater_attributes,
        deferred=frozenset(
            name for name, held in ((SURFACE_NAME, surface_deferred),
                                    (PARTICLES_NAME, particles_deferred))
            if held),
        device_particles=device_particles if not len(positions) else None,
        device_surface=device_surface,
    )


def _live_device_surface(solver):
    """Extract GPU-resident surface mesh for zero-copy live playback, or ``None``."""
    surface = getattr(solver, "surface", None)
    device_mesh_fn = getattr(surface, "device_mesh", None)
    if device_mesh_fn is None:
        return None
    from .liquid_preview import gpu_source
    from .liquid_preview.surface_gpu_renderer import surface_gpu_playback_enabled

    if not surface_gpu_playback_enabled():
        return None
    try:
        return device_mesh_fn(row_width=gpu_source.ROW_WIDTH)
    except Exception as exc:  # noqa: BLE001 - fall back to real Blender Mesh
        gpu_source.disable(f"device surface extraction failed: {exc}")
        return None


def _preview_device_positions(host, step):
    """Device snapshot for Liquid Preview's GPU path, or ``None`` (CPU path)."""
    snapshot = getattr(host, "device_positions_strided", None)
    if snapshot is None:
        return None
    from .liquid_preview import gpu_source

    if not gpu_source.available():
        return None
    try:
        count = int(host._live_count("particles"))
        stride = max(1, int(step))
        capacity = _point_capacity_for(-(-count // stride))
        return snapshot(step, row_width=gpu_source.ROW_WIDTH, capacity=capacity)
    except Exception as exc:  # noqa: BLE001 - never lose a frame to the fast path
        gpu_source.disable(f"device snapshot failed: {exc}")
        return None


@_cost_phase("cache_adaptation")
def prepare_cache_payload(scene, frame_data):
    """Normalize cached geometry and its declared Phase-3 attributes."""
    from ..io.cache import validate_optional_attributes

    fs = scene.fluidsim
    ds = _domain_settings(scene)
    from .liquid_display import viewport_families
    viewport_surface, viewport_particles = viewport_families(
        scene, getattr(ds, "surface_enabled", False))
    positions = np.asarray(
        _cache_array(frame_data, "positions", (0, 3)), dtype=np.float32)
    velocities = np.asarray(
        _cache_array(frame_data, "velocities", (0, 3)), dtype=np.float32)
    whitewater = np.asarray(
        _cache_array(frame_data, "whitewater", (0, 3)), dtype=np.float32)
    verts = np.asarray(
        _cache_array(frame_data, "surface_verts", (0, 3)), dtype=np.float32)
    tris = np.asarray(
        _cache_array(frame_data, "surface_tris", (0, 3)), dtype=np.int32)
    voxel_size = float(np.asarray(
        frame_data.get("voxel_size", getattr(ds, "voxel_size", 0.05))).item())
    inventory = validate_optional_attributes(frame_data)

    surface_values = _cached_values(fs.surface_attribute_mode, verts)
    if surface_values is None:
        particle_surface_values = _cached_named_values(
            frame_data, "particle", fs.surface_attribute_mode,
            positions, velocities)
        if particle_surface_values is not None:
            surface_values = _nearest_values(
                verts, positions, particle_surface_values, voxel_size * 2.0)
    particle_values = _cached_named_values(
        frame_data, "particle", fs.particle_attribute_mode, positions,
        velocities if len(velocities) == len(positions) else None)
    whitewater_velocities = frame_data.get("whitewater_velocities")
    if whitewater_velocities is not None:
        whitewater_velocities = np.asarray(whitewater_velocities, dtype=np.float32)
    whitewater_values = _cached_named_values(
        frame_data, "whitewater", fs.whitewater_attribute_mode,
        whitewater, whitewater_velocities)

    surface_attributes = {
        key: np.asarray(frame_data[cache_attribute_name("surface", key)])
        for key in inventory.get("surface", ())
    }
    particle_attributes = {
        key: np.asarray(frame_data[cache_attribute_name("particles", key)])
        for key in inventory.get("particles", ())
    }
    whitewater_attributes = {
        key: np.asarray(frame_data[cache_attribute_name("whitewater", key)])
        for key in inventory.get("whitewater", ())
    }
    if "type" not in whitewater_attributes:
        # A frame without a whitewater type predates physical type state.
        # Preserve it in Combined Whitewater only; never relabel as foam.
        whitewater_attributes["type"] = np.full(
            len(whitewater), LEGACY_UNCLASSIFIED, dtype=np.int32)
    else:
        whitewater_attributes["type"] = validate_type_values(
            whitewater_attributes["type"], allow_unclassified=False)
    if (str(fs.whitewater_attribute_mode) == "TYPE"
            and whitewater_values is None):
        whitewater_values = whitewater_attributes["type"]
    surface_attributes = _merge_selected_attribute(
        surface_attributes, fs.surface_attribute_mode, surface_values)
    particle_attributes = _merge_selected_attribute(
        particle_attributes, fs.particle_attribute_mode, particle_values)
    whitewater_attributes = _merge_selected_attribute(
        whitewater_attributes, fs.whitewater_attribute_mode,
        whitewater_values)

    step = _display_stride(fs)
    if step > 1 and len(positions):
        positions = positions[::step]
        particle_attributes = {
            key: np.asarray(value)[::step]
            for key, value in particle_attributes.items()
        }
    ww_step = _whitewater_display_stride(fs)
    if ww_step > 1 and len(whitewater):
        whitewater = whitewater[::ww_step]
        whitewater_attributes = {
            key: np.asarray(value)[::ww_step]
            for key, value in whitewater_attributes.items()
        }
    policies = {p.name: p for p in output_family_policy(scene, voxel_size=voxel_size)}
    return PublicationPayload(
        voxel_size=voxel_size, publish_surface=True,
        # Paused caches cannot ask a live solver to recover cleared geometry.
        retain_cache_geometry=hasattr(fs, "liquid_display_mode"),
        surface_visible=bool(fs.show_surface and getattr(ds, "surface_enabled", False)),
        viewport_surface=viewport_surface,
        viewport_particles=viewport_particles,
        surface_attribute_mode=str(fs.surface_attribute_mode),
        surface_verts=verts, surface_tris=tris,
        surface_attributes=surface_attributes,
        particles_visible=bool(fs.show_particles),
        particle_attribute_mode=str(fs.particle_attribute_mode),
        particle_radius=policies[PARTICLES_NAME].radius,
        particles=positions, particle_attributes=particle_attributes,
        whitewater_visible=bool(fs.show_whitewater and getattr(ds, "whitewater_enabled", False)),
        whitewater_output_mode=str(
            getattr(fs, "whitewater_output_mode", "COMBINED")),
        whitewater_attribute_mode=str(fs.whitewater_attribute_mode),
        whitewater_radius=policies[WHITEWATER_NAME].radius,
        whitewater=whitewater, whitewater_attributes=whitewater_attributes,
    )


@dataclass(frozen=True)
class OutputFamilyPolicy:
    """Resolved presentation facts; geometry/material construction stays local."""

    name: str
    family: str
    material: str
    radius_scale: float
    radius: float | None
    visible: bool
    legacy_visible: bool = False
    particle_type: WhitewaterType | None = None

    def visible_with_legacy(self, count=0):
        return self.visible or (self.legacy_visible and int(count) > 0)


def output_family_policy(scene, *, payload=None, voxel_size=None):
    """Resolve family membership, modes, materials and radii in one owner.

    Payload visibility/radii are already admitted facts (live or cache); refresh
    derives them from authored settings. Legacy points retain the combined lane
    in Separate mode. Shell creation deliberately ignores resolved visibility.
    """
    if payload is None:
        fs = scene.fluidsim
        ds = _domain_settings(scene)
        surface = bool(getattr(fs, "show_surface", False) and getattr(ds, "surface_enabled", False))
        particles = bool(getattr(fs, "show_particles", False))
        whitewater = bool(getattr(fs, "show_whitewater", False) and getattr(ds, "whitewater_enabled", False))
        mode = getattr(fs, "whitewater_output_mode", "COMBINED")
    else:
        # Publication consumes captured facts only; even scene settings may
        # have changed since payload admission and must not be reacquired.
        fs = None
        surface, particles, whitewater = (payload.surface_visible,
            payload.particles_visible, payload.whitewater_visible)
        mode = payload.whitewater_output_mode
    combined, separate = _whitewater_mode_flags(mode)
    particle_scale = float(getattr(fs, "particle_display_scale", 1.0))
    whitewater_scale = float(getattr(fs, "whitewater_display_scale", 1.0))
    particle_radius = (float(voxel_size) * 0.25 * particle_scale
                       if voxel_size is not None else None)
    whitewater_radius = (float(voxel_size) * 0.15 * whitewater_scale
                         if voxel_size is not None else None)
    if payload is not None:
        particle_radius, whitewater_radius = payload.particle_radius, payload.whitewater_radius
    return (
        OutputFamilyPolicy(SURFACE_NAME, "surface", "ensure_surface_material",
                           1.0, None, surface),
        OutputFamilyPolicy(PARTICLES_NAME, "particles", "ensure_particle_material",
                           particle_scale, particle_radius, particles),
        OutputFamilyPolicy(WHITEWATER_NAME, "whitewater", "ensure_whitewater_material",
                           whitewater_scale, whitewater_radius,
                           whitewater and combined, whitewater),
        OutputFamilyPolicy(FOAM_NAME, "whitewater", "ensure_foam_material",
                           whitewater_scale, whitewater_radius,
                           whitewater and separate, particle_type=WhitewaterType.FOAM),
        OutputFamilyPolicy(BUBBLES_NAME, "whitewater", "ensure_bubble_material",
                           whitewater_scale, whitewater_radius,
                           whitewater and separate, particle_type=WhitewaterType.BUBBLE),
        OutputFamilyPolicy(SPRAY_NAME, "whitewater", "ensure_spray_material",
                           whitewater_scale, whitewater_radius,
                           whitewater and separate, particle_type=WhitewaterType.SPRAY),
    )


def _prepare_family(scene, policy, materials, ds):
    if policy.family == "surface":
        obj = _ensure_object(scene, policy.name,
            lambda: _new_blender_id(bpy.data.meshes.new, policy.name), "MESH")
    else:
        keys = enabled_attribute_keys(ds, policy.family)
        obj = _ensure_point_object(scene, policy.name, keys)
        if getattr(obj, "type", None) == "POINTCLOUD" and obj.get(POINT_COUNT_TAG) == 0:
            previous = obj.data
            if _point_replacement_reason(previous, 0, False, keys) == "schema":
                # Guided setup may have created the empty shell before the user chose
                # attributes. Install the admitted schema before the first live frame.
                cloud = _new_prewarmed_pointcloud(obj.name, keys)
                _install_point_datablock(obj, cloud, previous)
                _STRUCTURAL_REPLACEMENTS["schema"] += 1
                _record_cost("structural_replacements")
    _ensure_material(getattr(materials, policy.material), scene, obj)
    return obj


@_cost_phase("output_preparation")
def ensure_output_shells(scene):
    """Create every persistent render target, independently of visibility."""
    _require_bpy()
    from . import materials

    ds = _domain_settings(scene)
    objects = []
    for policy in output_family_policy(scene):
        obj = _prepare_family(scene, policy, materials, ds)
        try:
            obj["fluidsim_owned"] = True
            obj["fluidsim_kind"] = "OUTPUT"
        except (AttributeError, TypeError):
            pass
        objects.append(obj)
    return tuple(objects)


@_cost_phase("output_preparation")
def prepare_outputs(scene):
    """Output Preparation: create enabled IDs/schema without geometry writes."""
    _require_bpy()
    from . import materials

    ds = _domain_settings(scene)
    for policy in output_family_policy(scene):
        if policy.visible:
            _prepare_family(scene, policy, materials, ds)


def _whitewater_mode_flags(mode: str) -> tuple[bool, bool]:
    mode = str(mode or "COMBINED").upper()
    if mode == "SEPARATE":
        return False, True
    if mode == "BOTH":
        return True, True
    return True, False


def _subset_aligned_attributes(attributes, indices, count):
    indices = np.asarray(indices, dtype=np.intp)
    result = {}
    for key, value in attributes.items():
        array = np.asarray(value)
        if array.ndim > 0 and len(array) == count:
            result[key] = np.ascontiguousarray(array[indices])
    return result


def _set_hidden(obj, hidden, *, viewport=True, render=True):
    """Assign output hide flags only when they change.

    Blender's ``Object.hide_viewport``/``hide_render`` RNA update re-syncs
    collections and tags a depsgraph relations rebuild on *every* assignment,
    equal value or not, so per-frame publication must not rewrite them.
    """
    hidden = bool(hidden)
    for enabled, name in ((viewport, "hide_viewport"), (render, "hide_render")):
        current = getattr(obj, name, None)  # unknown state: write it
        if enabled and (current is None or bool(current) != hidden):
            setattr(obj, name, hidden)


def _set_id_property(obj, key, value):
    """Write one ID property only when its value changes."""
    try:
        if obj.get(key) == value:
            return
        obj[key] = value
    except (AttributeError, TypeError):
        pass


def _publish_whitewater_points(
        scene, name, positions, attributes, attribute_mode, radius,
        ensure_material, *, legacy_unclassified_count=0):
    values = _selected_attribute_values(attributes, attribute_mode)
    colors = _values_to_colors(values) if values is not None else None
    obj = _ensure_point_object(
        scene, name,
        tuple(key for key in ATTRIBUTE_SPECS if key in attributes))
    if _supports_pointcloud():
        _swap_points(obj, positions, radius, colors, attributes)
    else:
        _swap_vertex_cloud(obj, positions, colors, attributes)
    _set_hidden(obj, False)
    _set_id_property(
        obj, LEGACY_UNCLASSIFIED_COUNT_TAG, int(legacy_unclassified_count))
    _ensure_material(ensure_material, scene, obj)
    return obj


def _hide_and_clear_output(scene, name):
    _clear_points(scene, name)
    obj = output_object(scene, name)
    if obj is not None:
        _set_hidden(obj, True)
        _set_id_property(obj, LEGACY_UNCLASSIFIED_COUNT_TAG, 0)


@_cost_phase("output_publication")
def publish_payload(scene, payload, *, preserve_preview_points=False):
    """Output Publication: mutate persistent IDs from owned facts only.

    This function has no solver, HostFrame, Warp-array, surface extraction, or
    synchronization access. Structural point-cloud fallback remains confined
    to ``_swap_points`` and is separately observable by reason.
    """
    _require_bpy()
    policies = {p.name: p for p in output_family_policy(scene, payload=payload)}
    deferred = getattr(payload, "deferred", frozenset())
    materials = None
    if (payload.retain_cache_geometry or payload.surface_visible or payload.viewport_surface
            or payload.particles_visible or payload.viewport_particles
            or payload.whitewater_visible):
        from . import materials

    if SURFACE_NAME in deferred:
        pass
    elif policies[SURFACE_NAME].visible or payload.viewport_surface or payload.retain_cache_geometry:
        if payload.publish_surface:
            values = _selected_attribute_values(
                payload.surface_attributes, payload.surface_attribute_mode)
            colors = _values_to_colors(values) if values is not None else None
            obj = _ensure_object(
                scene, SURFACE_NAME,
                lambda: _new_blender_id(
                    bpy.data.meshes.new, SURFACE_NAME), "MESH")
            _swap_mesh(
                obj, payload.surface_verts, payload.surface_tris, colors,
                payload.surface_attributes)
            _ensure_material(getattr(materials, policies[SURFACE_NAME].material), scene, obj)
    else:
        obj = output_object(scene, SURFACE_NAME)
        if obj is not None and obj.type == "MESH" and len(obj.data.vertices):
            _swap_mesh(
                obj,
                np.zeros((0, 3), dtype=np.float32),
                np.zeros((0, 3), dtype=np.int32),
            )

    particle_output = None
    if PARTICLES_NAME in deferred:
        pass
    elif policies[PARTICLES_NAME].visible or payload.viewport_particles or payload.retain_cache_geometry:
        values = _selected_attribute_values(
            payload.particle_attributes, payload.particle_attribute_mode)
        colors = _values_to_colors(values) if values is not None else None
        obj = _ensure_point_object(
            scene, PARTICLES_NAME,
            tuple(key for key in ATTRIBUTE_SPECS
                  if key in payload.particle_attributes))
        if _supports_pointcloud():
            _swap_points(
                obj, payload.particles, policies[PARTICLES_NAME].radius, colors,
                payload.particle_attributes)
        else:
            _swap_vertex_cloud(
                obj, payload.particles, colors, payload.particle_attributes)
        _ensure_material(getattr(materials, policies[PARTICLES_NAME].material), scene, obj)
        particle_output = obj
    else:
        _clear_points(scene, PARTICLES_NAME)

    if payload.whitewater_visible:
        particle_count = len(payload.whitewater)
        raw_types = payload.whitewater_attributes.get("type")
        if raw_types is None:
            raw_types = np.full(
                particle_count, LEGACY_UNCLASSIFIED, dtype=np.int32)
        type_values = validate_type_values(
            raw_types, allow_unclassified=True)
        if len(type_values) != particle_count:
            raise ValueError(
                "whitewater type length does not match point count")

        partitions = partition_type_indices(
            type_values, allow_unclassified=True)
        legacy_count = int(len(partitions[LEGACY_UNCLASSIFIED]))
        # Legacy cache points have no physical classification. Keep them on the
        # combined object even in Separate mode rather than dropping them or
        # falsely labelling them as foam.
        combined = policies[WHITEWATER_NAME]
        if combined.visible_with_legacy(legacy_count):
            _publish_whitewater_points(
                scene, WHITEWATER_NAME, payload.whitewater,
                payload.whitewater_attributes,
                payload.whitewater_attribute_mode,
                combined.radius, getattr(materials, combined.material),
                legacy_unclassified_count=legacy_count)
        else:
            _hide_and_clear_output(scene, WHITEWATER_NAME)

        typed_outputs = tuple(p for p in policies.values() if p.particle_type is not None)
        if any(p.visible for p in typed_outputs):
            for policy in typed_outputs:
                indices = partitions[policy.particle_type]
                attributes = _subset_aligned_attributes(
                    payload.whitewater_attributes, indices, particle_count)
                _publish_whitewater_points(
                    scene, policy.name, np.ascontiguousarray(
                        payload.whitewater[indices]), attributes,
                    payload.whitewater_attribute_mode,
                    policy.radius, getattr(materials, policy.material))
        else:
            for name in (FOAM_NAME, BUBBLES_NAME, SPRAY_NAME):
                _hide_and_clear_output(scene, name)
    else:
        for name in WHITEWATER_OUTPUT_NAMES:
            _hide_and_clear_output(scene, name)
    _record_published_points(
        scene, payload, preserve_preview_points=preserve_preview_points,
        particle_output=particle_output)
    _record_published_surface(scene, payload)
    from .liquid_display import apply_viewport
    apply_viewport(scene)
    return _sync_render_inputs(scene)

def _effective_voxel_size(scene, ds):
    """Cell size published point radii derive from, without a solver.

    Publication scales radii by the solver's voxel size, which is the authored
    ``voxel_size`` projected through the scene Quality tier; refreshing from
    the authored value alone would be 2x (Draft) or 0.5x (Final) off.
    """
    from ..sim.quality_contract import scale_quality_value
    from .solver_settings import scene_quality_fidelity

    return float(scale_quality_value(
        "voxel_size", float(getattr(ds, "voxel_size", 0.05)),
        scene_quality_fidelity(scene)))


def refresh_existing_output_settings(scene):
    """Apply display/material settings to existing output objects only."""
    _require_bpy()
    from . import liquid_display, materials

    # Metadata only: no solver readback or attribute/geometry reconstruction.
    ds = _domain_settings(scene)
    show_surface, show_particles = liquid_display._viewport_geometry(
        scene, getattr(ds, "surface_enabled", False),
        output_object(scene, SURFACE_NAME, ensure=False))
    viewport_visible = {SURFACE_NAME: show_surface, PARTICLES_NAME: show_particles}
    for policy in output_family_policy(scene, voxel_size=_effective_voxel_size(scene, ds)):
        obj = output_object(scene, policy.name)
        if obj is None:
            continue
        visible = policy.visible_with_legacy(obj.get(LEGACY_UNCLASSIFIED_COUNT_TAG, 0))
        _set_hidden(obj, not visible)
        if visible or viewport_visible.get(policy.name, False):
            if policy.radius is not None:
                _set_point_radius(obj, policy.radius)
            _ensure_material(getattr(materials, policy.material), scene, obj)
    liquid_display.apply_viewport(scene)
    return _sync_render_inputs(scene)


def ensure_render_visibility(scene):
    """Apply the resolved display/domain/mode policy to render flags only."""
    for policy in output_family_policy(scene):
        obj = output_object(scene, policy.name)
        if obj is not None:
            show = policy.visible_with_legacy(obj.get(LEGACY_UNCLASSIFIED_COUNT_TAG, 0))
            _set_hidden(obj, not show, viewport=False)


def configure_cycles_points(scene):
    """Resolve prepared point-cloud outputs for Cycles rendering."""
    for name in (PARTICLES_NAME, *WHITEWATER_OUTPUT_NAMES):
        obj = output_object(scene, name)
        if obj is None or obj.type != "POINTCLOUD":
            continue
        # Cycles renders point clouds natively; no additional mutation needed.


# Output families that still need a successful publication for each scene.
_DEFERRED_OUTPUTS: dict[int, set[str]] = {}


def clear_deferred_outputs(scene=None):
    if scene is None:
        _DEFERRED_OUTPUTS.clear()
    else:
        _DEFERRED_OUTPUTS.pop(scene_identity(scene), None)


def _live_deferral_active(scene) -> bool:
    """Timeline playing and no render job: hidden outputs can wait."""
    try:
        if bpy.app.is_job_running("RENDER"):
            return False
    except (AttributeError, TypeError, RuntimeError):
        return False
    from .ui_common import scene_animation_playing
    return scene_animation_playing(scene)


def should_defer_render_surface(scene) -> bool:
    """True when live playback can skip GPU render-SDF work until pause."""
    if not _live_deferral_active(scene):
        return False
    ds = _domain_settings(scene)
    if not getattr(ds, "surface_enabled", False):
        return False
    from .liquid_display import viewport_families
    viewport_surface, _ = viewport_families(scene, True)
    return not viewport_surface


def has_deferred_outputs(scene) -> bool:
    return scene_identity(scene) in _DEFERRED_OUTPUTS


def invalidate_deferred_outputs(scene):
    """Remove stale geometry without reading a solver that can no longer publish."""
    key = scene_identity(scene)
    pending = _DEFERRED_OUTPUTS.get(key)
    if not pending:
        return
    for name in tuple(pending):
        if name == SURFACE_NAME:
            obj = output_object(scene, name, ensure=False)
            if obj is not None and obj.type == "MESH" and len(obj.data.vertices):
                _swap_mesh(obj, np.zeros((0, 3), dtype=np.float32),
                           np.zeros((0, 3), dtype=np.int32))
        else:
            _clear_points(scene, name, ensure=False)
        pending.remove(name)
    clear_deferred_outputs(scene)


def catch_up_deferred_outputs(scene, sess):
    """Publish the outputs skipped during playback, once, at full fidelity."""
    if not has_deferred_outputs(scene):
        return None
    fs = getattr(scene, "fluidsim", None)
    if fs is None:
        clear_deferred_outputs(scene)
        return None
    if getattr(fs, "cache_playback_enabled", False):
        return None
    if not sess.active or not sess.owns_scene(scene):
        invalidate_deferred_outputs(scene)
        return None
    surface_pipe = getattr(sess.solver, "surface", None)
    if surface_pipe is not None:
        surface_pipe.defer_render_build = False
    return update_outputs(scene, sess, force_surface=True, defer_hidden=False)


def update_outputs(scene, sess, *, force_surface=False, defer_hidden=None):
    """Write current solver outputs into Blender datablocks.

    ``defer_hidden=None`` defers hidden render-only outputs while the timeline
    plays (see ``prepare_live_payload``); ``False`` publishes everything.
    """
    _require_bpy()
    if not sess.active:
        return
    if defer_hidden is None:
        defer_hidden = _live_deferral_active(scene)
    key = scene_identity(scene)
    pending = _DEFERRED_OUTPUTS.get(key, set())
    ds = _domain_settings(scene)
    surface = output_object(scene, SURFACE_NAME)
    has_surface = (surface is not None and surface.type == "MESH" and
                   len(surface.data.vertices) > 0)
    solver = sess.solver
    _record_cost("host_frame_acquisitions", phase="live_adaptation")
    if hasattr(solver, "host_frame"):
        host = solver.host_frame()
    else:
        from ..sim.frame_output import HostFrame
        host = HostFrame(solver)
    publish_surface = (
        force_surface or not has_surface or SURFACE_NAME in pending or
        host.should_publish_surface(
            getattr(ds, "live_surface_publish_cadence", 1))
    )
    payload = prepare_live_payload(
        scene, host, publish_surface=publish_surface,
        defer_hidden=defer_hidden)
    deferred = set(getattr(payload, "deferred", ()))
    if deferred:
        _DEFERRED_OUTPUTS[key] = pending | deferred
    publication = publish_payload(scene, payload)
    if deferred:
        _DEFERRED_OUTPUTS[key] = deferred
    else:
        clear_deferred_outputs(scene)
    from . import rigid_publication

    rigid_publication.publish_live(scene, sess)
    return publication


def update_outputs_from_cache_frame(scene, frame_data):
    """Write a cached frame snapshot into the regular Blender output objects."""
    _require_bpy()
    publication = publish_payload(scene, prepare_cache_payload(scene, frame_data),
                                  preserve_preview_points=True)
    clear_deferred_outputs(scene)
    from . import rigid_publication

    rigid_publication.publish_cache_frame(scene, frame_data)
    return publication


def _clear_points(scene, name, *, ensure=True):
    obj = output_object(scene, name) if ensure else output_object(scene, name, ensure=False)
    if obj is None:
        return
    if obj.type == "POINTCLOUD" and live_point_count(obj):
        _swap_points(obj, np.zeros((0, 3), dtype=np.float32), 0.01)
    elif obj.type == "MESH" and len(obj.data.vertices):
        _swap_vertex_cloud(obj, np.zeros((0, 3), dtype=np.float32))


def remove_output(scene, kind, *, expected_object=None):
    """Remove one identity-checked FluidSim-owned output object."""
    _require_bpy()
    allowed = {SURFACE_NAME, PARTICLES_NAME, *WHITEWATER_OUTPUT_NAMES}
    kind = str(kind)
    if kind not in allowed:
        raise ValueError(f"unsupported FluidSim output kind {kind!r}")
    obj = output_object(scene, kind)
    if obj is None:
        return False
    if expected_object is not None and obj is not expected_object:
        raise RuntimeError("FluidSim output identity changed before removal")
    if not bool(getattr(obj, "get", lambda *_args: False)("fluidsim_owned")):
        raise RuntimeError("refusing to remove an output not owned by FluidSim")
    _remove_output_object(obj)
    return True


def remove_outputs(scene=None):
    _require_bpy()
    clear_published_points()
    if scene is not None:
        objects = [
            output_object(scene, name)
            for name in (SURFACE_NAME, PARTICLES_NAME, *WHITEWATER_OUTPUT_NAMES)
        ]
    else:
        objects = [
            obj for obj in list(bpy.data.objects)
            if getattr(obj, "get", lambda *_args: None)(OUTPUT_TAG)
            in {SURFACE_NAME, PARTICLES_NAME, *WHITEWATER_OUTPUT_NAMES}
        ]
    for obj in objects:
        if obj is not None:
            _remove_output_object(obj)
    clear_deferred_outputs(scene)
