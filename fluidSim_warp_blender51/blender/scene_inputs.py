"""Blender scene-input translation state and lifecycle."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..sim.attributes import stable_source_id
from .scene_access import active_domain_settings
from .evaluated_geometry import (
    EvaluatedGeometry,
    TransformPolicy,
    read_positions,
    read_triangle_vertices,
)


@dataclass(frozen=True)
class SceneEvaluation:
    """Owned projections of one scene-input evaluation (no solver mutation)."""

    descriptors: tuple
    source_plans: tuple
    colliders: tuple
    force_fields: tuple
    height_source: object
    seeds: tuple
    session_generation: int


@dataclass(frozen=True)
class FrozenInputState:
    """Portable host snapshots; no Blender pointers or device allocations.

    The checkpoint's existing scalar mapping holds metadata and its ordinary
    named-array inventory holds the bytes. Schema 1 records only frozen inputs;
    per-frame collider motion history must be primed at the restore frame.
    """

    metadata: dict
    arrays: dict[str, np.ndarray]
    schema_version: int = 1

    def validated(self):
        from ..io.checkpoint import FROZEN_INPUT_ARRAY_PREFIX

        try:
            metadata = json.loads(json.dumps(self.metadata, allow_nan=False))
        except (ValueError, TypeError) as exc:
            raise ValueError("invalid frozen input metadata") from exc
        if (
            type(self.schema_version) is not int
            or self.schema_version != 1
            or not isinstance(self.arrays, dict)
            or not isinstance(metadata, dict)
            or set(metadata) != {"schema_version", "records"}
            or type(metadata["schema_version"]) is not int
            or metadata["schema_version"] != 1
            or not isinstance(metadata["records"], list)
        ):
            raise ValueError("unsupported frozen input schema")
        arrays = {}
        for name, value in self.arrays.items():
            array = np.asarray(value)
            if (
                not isinstance(name, str)
                or not name.startswith(FROZEN_INPUT_ARRAY_PREFIX)
                or array.dtype.kind not in "biuf"
                or not np.all(np.isfinite(array))
            ):
                raise ValueError("invalid frozen input array")
            array = np.array(array, copy=True, order="C")
            array.setflags(write=False)
            arrays[name] = array
        seen, used = set(), set()
        for record in metadata["records"]:
            if not isinstance(record, dict) or set(record) != {"key", "kind", "arrays", "values"}:
                raise ValueError("invalid frozen input record")
            key = record["key"]
            if (
                not isinstance(key, list)
                or len(key) != 3
                or any(not isinstance(v, str) or not v for v in key)
                or tuple(key) in seen
            ):
                raise ValueError("invalid or duplicate frozen input identity")
            seen.add(tuple(key))
            kind, fields, values = record["kind"], record["arrays"], record["values"]
            if not isinstance(fields, dict) or not isinstance(values, dict):
                raise ValueError("invalid frozen input fields")
            for name in fields.values():
                if not isinstance(name, str) or name not in arrays or name in used:
                    raise ValueError("missing or duplicate frozen input array")
                used.add(name)
            if kind == "MESH":
                if (
                    key[0] not in {"FROZEN_SOURCE_MESH", "STATIC_MESH"}
                    or set(fields) != {"vertices", "triangles"}
                    or set(values) != {"force_center", "had_degenerate"}
                ):
                    raise ValueError("invalid frozen mesh fields")
                vertices, triangles = arrays[fields["vertices"]], arrays[fields["triangles"]]
                if (
                    vertices.dtype != np.float32
                    or vertices.ndim != 2
                    or vertices.shape[1:] != (3,)
                    or triangles.dtype != np.int32
                    or triangles.ndim != 2
                    or triangles.shape[1:] != (3,)
                    or not len(vertices)
                    or not len(triangles)
                    or np.any(triangles < 0)
                    or np.any(triangles >= len(vertices))
                    or np.asarray(values["force_center"]).shape != (3,)
                    or not np.all(np.isfinite(values["force_center"]))
                    or not isinstance(values["had_degenerate"], bool)
                ):
                    raise ValueError("invalid frozen mesh geometry")
            elif kind == "POINTS":
                if key[1] != kind or set(fields) != {"positions"} or values:
                    raise ValueError("invalid frozen point fields")
                points = arrays[fields["positions"]]
                if points.dtype != np.float32 or points.ndim != 2 or points.shape[1:] != (3,):
                    raise ValueError("invalid frozen point geometry")
            elif kind == "VOLUME":
                if (
                    key[1] != kind
                    or fields
                    or set(values) != {"filepath", "transform", "sha256"}
                    or not isinstance(values["filepath"], str)
                    or not values["filepath"]
                    or np.asarray(values["transform"]).shape != (16,)
                    or not np.all(np.isfinite(values["transform"]))
                    or not isinstance(values["sha256"], str)
                    or len(values["sha256"]) != 64
                    or any(c not in "0123456789abcdef" for c in values["sha256"])
                ):
                    raise ValueError("invalid frozen volume placement")
            elif kind == "ANALYTIC":
                if (
                    key[1] != kind
                    or fields
                    or set(values) != {"position", "rotation", "half_extents", "radius", "height"}
                ):
                    raise ValueError("invalid frozen analytic placement")
                for name, shape in (
                    ("position", (3,)),
                    ("rotation", (4,)),
                    ("half_extents", (3,)),
                    ("radius", ()),
                    ("height", ()),
                ):
                    value = np.asarray(values[name])
                    if (
                        value.shape != shape
                        or value.dtype.kind not in "iuf"
                        or not np.all(np.isfinite(value))
                    ):
                        raise ValueError("invalid frozen analytic placement")
            else:
                raise ValueError("unknown frozen input kind")
        if used != set(arrays):
            raise ValueError("unreferenced frozen input arrays")
        return FrozenInputState(metadata, arrays)

    def validate_dependencies(self):
        """External VDB data must still be the bytes originally captured."""
        from ..io.cache_schema import sha256_file

        for record in self.metadata["records"]:
            if record["kind"] == "VOLUME":
                values = record["values"]
                path = Path(values["filepath"])
                if not path.is_file() or sha256_file(path) != values["sha256"]:
                    raise ValueError("Volume dependency changed or disappeared; restart the bake")


def frozen_input_keys(scene):
    """Persistent roster expected by the same frozen-input gather lanes."""
    from ..sim import rigid_scene

    result = set()
    for obj in scene.objects:
        pg = getattr(obj, "fluidsim", None)
        if pg is None or not getattr(pg, "enabled", False) or getattr(obj, "hide_viewport", False):
            continue
        role = getattr(pg, "role", "NONE")
        if role == "COLLIDER":
            if getattr(obj, "type", None) == "MESH" and rigid_scene.is_static_collider(obj):
                result.add(("STATIC_MESH", persistent_source_key(obj), "FIRST_SIM_FRAME"))
            continue
        if getattr(pg, "mesh_evaluation_mode", "FIRST_SIM_FRAME") == "EVERY_SIM_FRAME":
            continue
        identity = persistent_source_key(obj)
        schema = int(getattr(pg, "source_ui_schema_version", 0) or 0)
        source_region = getattr(pg, "source_region_kind", "ANALYTIC") if schema >= 3 else "ANALYTIC"
        sink_region = getattr(pg, "sink_region_kind", "ANALYTIC") if schema >= 3 else "ANALYTIC"
        if uses_native_source_plan(pg):
            if role == "SOURCE" and source_region == "POINTS":
                dependency = getattr(pg, "point_input_object", None) or obj
                kind = "POINTS"
            elif (
                (role == "SOURCE" and source_region == "VOLUME_GRID")
                or (role == "SINK" and sink_region == "VOLUME_GRID")
                or getattr(pg, "field_region_kind", "ANALYTIC") == "VOLUME_GRID"
                or getattr(pg, "field_value_source", "CONSTANT") == "VOLUME_GRID"
            ):
                dependency = getattr(pg, "volume_input_object", None) or obj
                kind = "VOLUME"
            else:
                dependency, kind = obj, "ANALYTIC"
            result.add((identity, kind, persistent_source_key(dependency)))
        elif role in {"SOURCE", "SINK"}:
            if int(getattr(pg, "source_ui_schema_version", 0) or 0) >= 3:
                region = getattr(
                    pg, "source_region_kind" if role == "SOURCE" else "sink_region_kind", "ANALYTIC"
                )
            else:
                region = legacy_region_kinds(pg)[role == "SINK"]
            if region in {"MESH_SOLID", "MESH_SHELL"}:
                dependency = getattr(pg, "mesh_object", None) or obj
                result.add(("FROZEN_SOURCE_MESH", identity, persistent_source_key(dependency)))
    return result


def validate_frozen_scene(state, scene):
    """Refuse stale/missing snapshots before admission replaces any solver."""
    state = state.validated()
    state.validate_dependencies()
    saved = {tuple(record["key"]) for record in state.metadata["records"]}
    if saved != frozen_input_keys(scene):
        raise ValueError("Frozen input roster differs from the scene; restart the bake")
    return state


def _effective_source_target(scene, pg) -> int:
    """Resolve one source occupancy through the shared 0..64 contract."""
    from ..sim.quality_contract import (
        AuthoredQualitySettings,
        SourceSamplingMode,
        SourceSamplingSettings,
        resolve_quality,
        resolve_source_sampling,
        scale_quality_value,
    )

    schema = int(getattr(pg, "source_ui_schema_version", 0) or 0)
    from .solver_settings import scene_quality_fidelity

    fs = active_domain_settings(scene)
    # Source occupancy inherits the scene-level Quality tier so emitted density
    # tracks the solver's rescaled particles-per-voxel rather than fighting it.
    fidelity = scene_quality_fidelity(scene)
    quality = resolve_quality(
        AuthoredQualitySettings(
            voxel_size=scale_quality_value(
                "voxel_size", float(getattr(fs, "voxel_size", 0.1)), fidelity),
            liquid_sampling=scale_quality_value(
                "particles_per_voxel",
                float(getattr(fs, "particles_per_voxel", 8.0)), fidelity)),
        ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)),
    )
    if schema < 4:
        sampling = SourceSamplingSettings(
            SourceSamplingMode.LEGACY_ABSOLUTE,
            legacy_absolute=float(getattr(pg, "emit_rate", 8.0)))
    else:
        raw_mode = str(getattr(pg, "source_sampling_mode", "INHERIT"))
        try:
            mode = SourceSamplingMode(raw_mode)
        except ValueError:
            mode = SourceSamplingMode.LEGACY_ABSOLUTE
        sampling = SourceSamplingSettings(
            mode=mode,
            multiplier=float(getattr(pg, "source_sampling_multiplier", 1.0)),
            legacy_absolute=float(getattr(pg, "emit_rate", 8.0)),
        )
    return resolve_source_sampling(quality, sampling).target_per_voxel


def _object_identity(obj):
    as_pointer = getattr(obj, "as_pointer", None)
    return int(as_pointer()) if as_pointer is not None else id(obj)

_PERSISTENT_ID = "fluidsim_persistent_id"
# Name of the object the stored identity was issued to. Duplicating an object
# (Shift+D) copies both custom properties; the copy then carries another
# object's name here, which is how it is told apart from a rename.
_PERSISTENT_OWNER = "fluidsim_persistent_owner"


def _object_named(name):
    try:
        import bpy

        return bpy.data.objects.get(name)
    except (ImportError, AttributeError, TypeError):
        return None


def persistent_source_key(obj) -> str:
    """Return a process-independent source identity stored with the object.

    Local objects receive a UUID custom property that survives save/reopen.
    Read-only linked objects fall back to their library path and full name.
    A duplicate whose identity still belongs to its original is re-issued
    its own identity; a renamed object keeps its identity.
    """
    try:
        existing = str(obj.get(_PERSISTENT_ID, "") or "")
        owner = str(obj.get(_PERSISTENT_OWNER, "") or "")
    except (AttributeError, TypeError):
        existing = owner = ""
    name = str(getattr(obj, "name_full", getattr(obj, "name", "object")))
    if existing and owner != name:
        original = _object_named(owner) if owner else None
        try:
            duplicate = (original is not None and original is not obj
                         and str(original.get(_PERSISTENT_ID, "") or "") == existing)
        except (AttributeError, TypeError):
            duplicate = False
        if duplicate:
            existing = ""
        else:
            try:
                obj[_PERSISTENT_OWNER] = name
            except (AttributeError, TypeError, RuntimeError):
                pass
    if existing:
        return existing
    name = str(getattr(obj, "name_full", getattr(obj, "name", "object")))
    library = str(getattr(getattr(obj, "library", None), "filepath", "") or "")
    if library:
        basis = f"library:{library}:{name}"
    else:
        try:
            import bpy

            blend_path = str(getattr(bpy.data, "filepath", "") or "")
        except (ImportError, AttributeError):
            blend_path = ""
        data_name = str(getattr(getattr(obj, "data", None), "name_full", "") or "")
        basis = f"local:{blend_path}:{name}:{data_name}"
    value = f"object:{hashlib.sha256(basis.encode('utf-8')).hexdigest()}"
    try:
        obj[_PERSISTENT_ID] = value
        obj[_PERSISTENT_OWNER] = name
        return value
    except (AttributeError, TypeError, RuntimeError):
        return f"object-name:{getattr(obj, 'name_full', getattr(obj, 'name', 'object'))}"


def _data_identity(obj):
    data = getattr(obj, "data", getattr(obj, "mesh", None))
    return _object_identity(data) if data is not None else 0


def _depsgraph_updates(depsgraph):
    updated_ids = set()
    for update in getattr(depsgraph, "updates", ()):
        updated = getattr(update, "id", None)
        updated = getattr(updated, "original", updated)
        if updated is not None:
            updated_ids.add(_object_identity(updated))
    return updated_ids


def _array_signature(array):
    contiguous = np.ascontiguousarray(array)
    return contiguous.shape, str(contiguous.dtype), contiguous.tobytes()


def _cache_signature(object_id, device, verts, tris, matrix_world):
    return (object_id, device, _array_signature(verts), _array_signature(tris),
            _array_signature(np.ascontiguousarray(matrix_world, dtype=np.float32)))


def _referenced_bounds(world_verts, tris):
    """Bounds of the vertices the triangles reference.

    Equal to ``world_verts[np.unique(tris)].min/max(axis=0)``: a boolean
    mask selects the same rows in the same (ascending) order, without the
    sort/hash, which cost ~24 ms per call at 200k triangles and ran twice on
    every rebuild of a moving collider.
    """
    used = np.zeros(len(world_verts), dtype=bool)
    used[tris.reshape(-1)] = True
    points = world_verts[used]
    return points.min(axis=0), points.max(axis=0)


def _height_profile(pixels, width, height, scale):
    """Transposed Rec. 709 luminance of RGBA pixels, times ``scale``.

    Bit for bit ``((r*0.2126 + g*0.7152) + b*0.0722).T * scale`` in float32,
    as a C-contiguous ``(width, height)`` array: the same float32 operations
    on every pixel, in the same order. Working through bands of rows keeps
    each band in cache and writes it straight into its transposed place; the
    whole-image temporaries and the cache-hostile 16 MiB transposing copy
    cost ~95 ms per sync for a 2048^2 image.
    """
    rgba = pixels.reshape(height, width, 4)
    profile = np.empty((width, height), dtype=np.float32)
    for start in range(0, height, _HEIGHT_PROFILE_BAND_ROWS):
        band = rgba[start:start + _HEIGHT_PROFILE_BAND_ROWS]
        luminance = np.multiply(band[..., 0], 0.2126)
        term = np.multiply(band[..., 1], 0.7152)
        luminance += term
        np.multiply(band[..., 2], 0.0722, out=term)
        luminance += term
        luminance *= scale
        profile[:, start:start + _HEIGHT_PROFILE_BAND_ROWS] = luminance.T
    return profile


_HEIGHT_PROFILE_BAND_ROWS = 16


class StagedMesh:
    """Identity stand-in for a collider/source mesh during admission staging.

    Admission gathers evaluated geometry on the CPU only to plan capacity and
    bind descriptors; no BVH is queried until the committed replacement
    materializes real meshes on its device. Building a CPU ``wp.Mesh`` here
    cost ~140 ms per 200k triangles on every Initialize/Reset/plan refresh,
    for a BVH that was then discarded. Descriptors hold this object until
    :meth:`SceneInputs.materialize_device_meshes` swaps in the real mesh by
    identity. It has no ``id``, so any premature query fails loudly.
    """

    __slots__ = ("__weakref__",)

    def __repr__(self):
        return "<StagedMesh: not materialized>"


def _watertight_triangles(tris):
    """True when every triangle edge is shared by exactly two faces.

    Vectorized: the scalar Python loop this replaces cost ~450 ms at 123k
    triangles and ran on every mesh rebuild. Semantics are unchanged,
    including the degenerate cases pinned by
    tests/test_scene_bridge_collider_cache.py::test_watertight_triangles_semantics.
    """
    tris = np.asarray(tris, dtype=np.int32).reshape(-1, 3)
    if tris.size == 0:
        return False
    edges = np.concatenate((tris[:, (0, 1)], tris[:, (1, 2)], tris[:, (2, 0)]))
    edges = np.sort(edges, axis=1)
    _unique, counts = np.unique(edges, axis=0, return_counts=True)
    return bool(np.all(counts == 2))


def _entry_is_watertight(entry):
    """Evaluate (once, lazily) whether a cached mesh entry is watertight.

    Only SOLID mesh sinks consume this, so it must never be computed on the
    collider/source gather path. Memoized into the cache entry.
    """
    cached = entry.get("watertight")
    if cached is None:
        cached = _watertight_triangles(entry["watertight_tris"])
        entry["watertight"] = cached
    return cached


def _set_mesh_error(pg, message):
    try:
        pg.mesh_error = str(message)
    except (AttributeError, TypeError):
        pass


def _set_source_status(pg, severity="", code="", message=""):
    """Update the bounded RNA presentation snapshot; never compile from draw."""
    try:
        pg.source_status_severity = str(severity)
        pg.source_status_code = str(code)
        pg.source_status_message = str(message)
    except (AttributeError, TypeError):
        pass


_SOURCE_STATUS_TEXT = (
    "source_status_severity", "source_status_code", "source_status_message")
_SOURCE_STATUS_FIELDS = _SOURCE_STATUS_TEXT + (
    "source_status_emitted", "source_status_capacity_limited")


def _feeds_simulation(pg):
    """A tagged role or an auto-injected seed; not a camera, light or output."""
    return (getattr(pg, "role", "NONE") != "NONE"
            or bool(getattr(pg, "auto_inject_seed", False)))


def _source_status_values(pg):
    return {name: getattr(pg, name, None) for name in _SOURCE_STATUS_FIELDS}


def _write_changed_status(pg, values):
    """Write only the status fields whose value differs from what is stored.

    An RNA write tags the object for re-evaluation even when the value is the
    same, and this runs after every live step.
    """
    for name, value in values.items():
        try:
            if getattr(pg, name, None) != value:
                setattr(pg, name, value)
        except (AttributeError, TypeError):
            pass


def _scene_contains_object(scene, obj):
    getter = getattr(scene.objects, "get", None)
    if getter is not None:
        return getter(getattr(obj, "name", "")) is obj
    return obj in scene.objects


def _normalized_axis(matrix, column=2):
    axis = np.asarray(matrix[:3, column], dtype=np.float64)
    length = float(np.linalg.norm(axis))
    return ((0.0, 0.0, 1.0) if length < 1.0e-8
            else tuple(float(value) for value in axis / length))


def _guide_control_points(obj, matrix, direction):
    """Return up to four world-space curve controls for the GPU guide proxy."""
    points = []
    for spline in getattr(getattr(obj, "data", None), "splines", ()):
        controls = (getattr(spline, "bezier_points", ())
                    or getattr(spline, "points", ()))
        for control in controls:
            co = np.asarray(getattr(control, "co", ()), dtype=np.float64)
            if co.size < 3:
                continue
            world = matrix @ np.array((co[0], co[1], co[2], 1.0))
            points.append(tuple(float(value) for value in world[:3]))
    if len(points) > 4:
        indices = np.linspace(0, len(points) - 1, 4).round().astype(int)
        points = [points[index] for index in indices]
    if len(points) < 2:
        center = np.asarray(matrix[:3, 3], dtype=np.float64)
        points = [tuple(center), tuple(center + np.asarray(direction))]
    return tuple(points)


# The source UI schema new source/sink/field objects are stamped with
# (``source_ui_schema_version``): from 3 the runtime reads the Emission/Removal
# Region kinds, from 4 the Source Fill Target sampling controls, and from 5
# First Sim Frame freezes point/volume/field inputs (B47). Files below 5 are
# migrated once on load by ``sources.migrate_source_schema``.
CURRENT_SOURCE_UI_SCHEMA = 5


def legacy_region_kinds(pg) -> tuple[str, str]:
    """``(source, sink)`` region kinds a pre-schema-3 object is simulated with.

    Before schema 3 the region kinds were not read; the legacy geometry mode
    (and sink region mode) decided the mesh region instead.
    """
    mesh = getattr(pg, "geometry_mode", "ANALYTIC") == "MESH"
    source = "MESH_SHELL" if mesh else "ANALYTIC"
    sink = ("MESH_SOLID" if mesh and getattr(pg, "sink_region_mode", "SOLID") == "SOLID"
            else "MESH_SHELL" if mesh else "ANALYTIC")
    return source, sink


def uses_native_source_plan(pg) -> bool:
    """True when ``pg`` is a point, volume or field input.

    Those are translated by :meth:`SceneInputs.gather_source_plans` into
    native source plans whose evaluation cadence is ``mesh_evaluation_mode``;
    analytic and mesh sources/sinks remain legacy descriptors. Below source UI
    schema 3 the runtime ignores the region kinds, so only fields qualify.
    """
    role = getattr(pg, "role", "NONE")
    if role == "FIELD" or (
            role == "SOURCE"
            and getattr(pg, "source_mode", "PARTICLES") == "FIELD"):
        return True
    if int(getattr(pg, "source_ui_schema_version", 0) or 0) < 3:
        return False
    if role == "SOURCE":
        return getattr(pg, "source_region_kind", "ANALYTIC") in {"POINTS", "VOLUME_GRID"}
    if role == "SINK":
        return getattr(pg, "sink_region_kind", "ANALYTIC") == "VOLUME_GRID"
    return False


class SceneInputs:
    """Own animated-object history and reusable collider mesh state."""

    def __init__(self):
        self.device = "cuda:0"
        # A staged evaluation keeps CPU geometry behind StagedMesh stand-ins
        # until materialize_device_meshes commits the selected device.
        self.stage_meshes = False
        self.clear()

    def clear(self):
        # Break every descriptor reference before dropping the cache owner.  A
        # CUDA ``wp.Mesh`` owns its BVH plus point/index arrays, so merely
        # replacing the cache dictionary is not sufficient when installed
        # source/collider descriptors still reference the same mesh.
        owned_meshes = set()
        device_meshes = set()
        for entry in getattr(self, "_evaluated_mesh_cache", {}).values():
            mesh = entry.get("mesh")
            if mesh is not None:
                owned_meshes.add(id(mesh))
                if str(entry.get("device", "")).startswith("cuda"):
                    device_meshes.add(id(mesh))
            entry["mesh"] = None
        for consumer in getattr(self, "_mesh_consumers", ()):
            if id(getattr(consumer, "mesh", None)) in owned_meshes:
                consumer.mesh = None
        self.last_clear_device_resource_count = len(device_meshes)
        self.total_device_resource_releases = (
            getattr(self, "total_device_resource_releases", 0)
            + len(device_meshes)
        )

        # A clear denotes Initialize/Reset/load and creates a fresh host-only
        # lifecycle namespace. It is deliberately not saved in RNA.
        self._session_generation = getattr(self, "_session_generation", 0) + 1
        self._collider_prev = {}
        self._collider_rotation_prev = {}
        # The sample each history entry replaced, so a frame that has already
        # been evaluated can still be re-evaluated from the one before it.
        self._collider_prev_before = {}
        self._collider_rotation_prev_before = {}
        self._evaluated_mesh_cache = {}
        self._mesh_consumers = []
        self._source_mesh_cache_keys = set()
        self._collider_mesh_cache_keys = set()
        # First Sim Frame point/volume/field inputs captured for this
        # lifecycle; see _native_plan_input.
        self._native_plan_inputs = {}
        self._native_plan_keys = set()
        self._frozen_volume_hashes = {}
        self._native_plan_regions = {}
        self._sync_generation = 0
        # Compatibility alias for older diagnostics/tests.
        self._collider_mesh_cache = self._evaluated_mesh_cache
        self.evaluated_mesh_cache_stats = {"rebuilds": 0, "reuses": 0}
        self.collider_mesh_cache_stats = self.evaluated_mesh_cache_stats

    def export_frozen_state(self) -> FrozenInputState:
        """Copy frozen CPU inputs into deterministic, portable checkpoint slots."""
        from ..io.cache_schema import sha256_file
        from ..io.checkpoint import FROZEN_INPUT_ARRAY_PREFIX

        records, arrays = [], {}

        def record(key, kind, values, **channels):
            fields = {}
            for field, value in sorted(channels.items()):
                name = f"{FROZEN_INPUT_ARRAY_PREFIX}{len(records):06d}_{field}"
                arrays[name] = value
                fields[field] = name
            records.append(dict(key=list(key), kind=kind, values=values, arrays=fields))

        for key, entry in sorted(self._evaluated_mesh_cache.items(), key=lambda item: str(item[0])):
            if key[0] in {"FROZEN_SOURCE_MESH", "STATIC_MESH"}:
                record(
                    key,
                    "MESH",
                    dict(
                        force_center=list(entry["force_center"]),
                        had_degenerate=bool(entry["had_degenerate"]),
                    ),
                    vertices=entry["vertices"],
                    triangles=entry["triangles"],
                )
        for key, value in sorted(self._native_plan_inputs.items()):
            kind = key[1]
            if kind == "POINTS":
                record(key, kind, {}, positions=value)
            elif kind == "VOLUME":
                filepath, transform = value
                digest = self._frozen_volume_hashes.get(key)
                if digest is None:
                    digest = sha256_file(filepath)
                    self._frozen_volume_hashes[key] = digest
                record(key, kind, dict(filepath=filepath, transform=list(transform), sha256=digest))
            else:
                record(key, kind, value)
        state = FrozenInputState(dict(schema_version=1, records=records), arrays).validated()
        state.validate_dependencies()
        return state

    def restore_frozen_state(self, state: FrozenInputState) -> None:
        """Install validated host snapshots before admission evaluates the scene.

        Mesh placeholders are materialized on the admitted device by the
        established staging seam. Dynamic motion history is deliberately empty.
        """
        state = state.validated()
        state.validate_dependencies()
        meshes, native, volume_hashes = {}, {}, {}
        for record in state.metadata["records"]:
            key, kind = tuple(record["key"]), record["kind"]
            fields, values = record["arrays"], record["values"]
            if kind == "MESH":
                vertices, triangles = (
                    state.arrays[fields["vertices"]],
                    state.arrays[fields["triangles"]],
                )
                low, high = _referenced_bounds(vertices, triangles)
                meshes[key] = dict(
                    vertices=vertices,
                    triangles=triangles,
                    force_center=tuple(values["force_center"]),
                    had_degenerate=values["had_degenerate"],
                    aabb_min=low,
                    aabb_max=high,
                    watertight=None,
                    watertight_tris=triangles,
                    mesh=StagedMesh(),
                    device="cpu",
                    signature=None,
                    data_id=None,
                    matrix_signature=None,
                    sync_generation=None,
                    frame=None,
                )
                if key[0] == "FROZEN_SOURCE_MESH":
                    shared = next(
                        (
                            entry
                            for other, entry in meshes.items()
                            if other != key
                            and other[0] == key[0]
                            and other[2] == key[2]
                            and np.array_equal(entry["vertices"], vertices)
                            and np.array_equal(entry["triangles"], triangles)
                            and tuple(entry["force_center"]) == tuple(values["force_center"])
                        ),
                        None,
                    )
                    if shared is not None:
                        meshes[key] = shared
            elif kind == "POINTS":
                native[key] = state.arrays[fields["positions"]]
            elif kind == "VOLUME":
                native[key] = (values["filepath"], tuple(values["transform"]))
                volume_hashes[key] = values["sha256"]
            else:
                native[key] = {
                    name: tuple(value) if isinstance(value, list) else value
                    for name, value in values.items()
                }
        self.clear()
        self._evaluated_mesh_cache.update(meshes)
        self._native_plan_inputs.update(native)
        self._frozen_volume_hashes.update(volume_hashes)

    def begin_sync(self):
        """Return a token that deduplicates extraction within one scene sync."""
        self._sync_generation += 1
        return self._sync_generation

    def evaluate(self, scene, depsgraph=None, *, device, staged=False,
                 include_sources=True, capture_first_mesh=True,
                 include_auto_seeds=False):
        """Own the device, generation and mesh lifetime recipe for one capture.

        Admission requests CPU staging and clears this owner if planning fails.
        Session decides whether source edits are admissible and installs the
        returned lanes; refusing sources still refreshes colliders/forces/height.
        First/Every Sim Frame freezing remains owned by the gatherers below.
        """
        if depsgraph is None:
            import bpy
            depsgraph = bpy.context.evaluated_depsgraph_get()
        self.device = "cpu" if staged else str(device)
        self.stage_meshes = bool(staged)
        generation = self.begin_sync()
        self._evaluation_active = True
        try:
            descriptors = tuple(self.gather_sources(
                scene, depsgraph, capture_first_mesh=capture_first_mesh,
                sync_generation=generation)) if include_sources else ()
            plans = tuple(self.gather_source_plans(
                scene, depsgraph)) if include_sources else ()
            colliders = tuple(self.gather_colliders(
                scene, depsgraph, sync_generation=generation))
            force_fields = tuple(self.gather_force_fields(scene, depsgraph))
            height_source = self.gather_height_source(scene, depsgraph)
            seeds = ()
            if include_auto_seeds:
                from . import sources
                seeds = tuple(sources.prepare_auto_seeds(scene, depsgraph))
            if staged or any(isinstance(e.get("mesh"), StagedMesh)
                             for e in self._evaluated_mesh_cache.values()):
                # Register bindings before admission performs fallible planning.
                self.materialize_device_meshes(
                    descriptors, colliders, "cpu" if staged else self.device, staged=staged)
            return SceneEvaluation(
                descriptors, plans, colliders, force_fields, height_source,
                seeds, self._session_generation)
        finally:
            self._evaluation_active = False
            self._prune_evaluated_mesh_cache()

    def _prune_evaluated_mesh_cache(self):
        if getattr(self, "_evaluation_active", False):
            return
        active = self._source_mesh_cache_keys | self._collider_mesh_cache_keys
        for cache_key in list(self._evaluated_mesh_cache):
            if cache_key not in active:
                del self._evaluated_mesh_cache[cache_key]

    def _evaluated_mesh(self, obj, depsgraph, cache_key, *, force_refresh=False,
                        sync_generation=None, strict_degenerate=True,
                        matrix_override=None):
        """Return one validated, triangulated world-space Warp mesh cache entry.

        ``matrix_override`` replaces the object's world matrix (a Dynamic
        collider is built from its authored pose, not its published one)."""
        import warp as wp

        object_id = _object_identity(obj)
        data_id = _data_identity(obj)
        updated_ids = _depsgraph_updates(depsgraph)
        frame = getattr(getattr(depsgraph, "scene", None), "frame_current", None)
        entry = self._evaluated_mesh_cache.get(cache_key)
        matrix_world = (
            obj.matrix_world if matrix_override is None else matrix_override)
        matrix = np.asarray(matrix_world, dtype=np.float32)
        matrix_signature = _array_signature(matrix)
        # ``updates`` is filled only inside an update handler; a bake syncs
        # after frame_set from evaluated_depsgraph_get(), where it is always
        # empty. A frame change always tags the scene, so an empty list on a
        # new frame means "unknown", not "nothing moved": re-read the mesh
        # (the signature check below still reuses an unchanged upload). B30.
        updates_known = bool(updated_ids) or entry is None or entry.get("frame") == frame
        if (not force_refresh and entry is not None
                and entry["device"] == self.device
                and entry["data_id"] == data_id
                and entry["matrix_signature"] == matrix_signature
                and (entry.get("sync_generation") == sync_generation
                     or (updates_known and object_id not in updated_ids
                         and data_id not in updated_ids))):
            if strict_degenerate and entry.get("had_degenerate", False):
                return None, "evaluated mesh contains degenerate triangles"
            entry["frame"] = frame
            self.collider_mesh_cache_stats["reuses"] += 1
            return entry, ""

        geometry = EvaluatedGeometry(obj, depsgraph)
        matrix = geometry.world_matrix(
            TransformPolicy.EVALUATED, override=matrix_override)
        matrix_signature = _array_signature(matrix)
        with geometry.mesh() as mesh:
            if mesh is None:
                return None, "evaluated mesh is unavailable"
            mesh.calc_loop_triangles()
            if len(mesh.vertices) == 0 or len(mesh.loop_triangles) == 0:
                return None, "evaluated mesh has no triangles"
            verts = read_positions(mesh)
            tris = read_triangle_vertices(mesh)
            # Everything below is a pure function of these bytes and the device,
            # so unchanged geometry reuses the entry without recomputing it.
            local_geometry = (
                object_id, matrix_signature, verts.tobytes(), tris.tobytes())
            if (entry is not None and entry["device"] == self.device
                    and entry.get("local_geometry") == local_geometry
                    and not (strict_degenerate and entry["had_degenerate"])):
                entry["sync_generation"] = sync_generation
                entry["frame"] = frame
                self.collider_mesh_cache_stats["reuses"] += 1
                return entry, ""
            world_verts = np.ascontiguousarray(
                verts @ matrix[:3, :3].T + matrix[:3, 3],
                dtype=np.float32,
            )
            aabb_min, aabb_max = _referenced_bounds(world_verts, tris)
            diagonal = float(np.linalg.norm(aabb_max - aabb_min))
            edges_a = world_verts[tris[:, 1]] - world_verts[tris[:, 0]]
            edges_b = world_verts[tris[:, 2]] - world_verts[tris[:, 0]]
            area2 = np.linalg.norm(np.cross(edges_a, edges_b), axis=1)
            valid = area2 > (1.0e-12 * max(1.0, diagonal * diagonal))
            had_degenerate = not np.all(valid)
            if strict_degenerate and had_degenerate:
                return None, "evaluated mesh contains degenerate triangles"
            if not np.any(valid):
                return None, "evaluated mesh contains only degenerate triangles"
            if had_degenerate:
                tris = tris[valid]
                # Dropped triangles can leave vertices unreferenced.
                aabb_min, aabb_max = _referenced_bounds(world_verts, tris)
            tris = np.ascontiguousarray(tris, dtype=np.int32)
        signature = _cache_signature(
            object_id, self.device, verts, tris, matrix)
        if entry is not None and entry["signature"] == signature:
            entry["local_geometry"] = local_geometry
            entry["had_degenerate"] = had_degenerate
            entry["sync_generation"] = sync_generation
            entry["frame"] = frame
            self.collider_mesh_cache_stats["reuses"] += 1
            return entry, ""

        if self.stage_meshes:
            # Admission staging: nothing queries a BVH before the committed
            # replacement materializes its own on the solver device.
            warp_mesh = StagedMesh()
        else:
            points = wp.array(world_verts, dtype=wp.vec3, device=self.device)
            indices = wp.array(
                tris.reshape(-1), dtype=wp.int32, device=self.device)
            warp_mesh = wp.Mesh(points=points, indices=indices)
        entry = {
            "signature": signature,
            "local_geometry": local_geometry,
            "device": self.device,
            "data_id": data_id,
            "matrix_signature": matrix_signature,
            "sync_generation": sync_generation,
            "frame": frame,
            "had_degenerate": had_degenerate,
            "mesh": warp_mesh,
            # Owned immutable adapter values for Phase 2 plans. No evaluated
            # mesh or mathutils proxy survives to persistent solver state.
            "vertices": np.ascontiguousarray(world_verts, dtype=np.float32),
            "triangles": np.ascontiguousarray(tris, dtype=np.int32),
            "aabb_min": aabb_min,
            "aabb_max": aabb_max,
            "force_center": tuple(float(value) for value in matrix[:3, 3]),
            # Deferred: computed on first SOLID-sink read via
            # _entry_is_watertight(). None means "not evaluated yet".
            "watertight": None,
            "watertight_tris": tris,
        }
        self._evaluated_mesh_cache[cache_key] = entry
        self.collider_mesh_cache_stats["rebuilds"] += 1
        return entry, ""

    def materialize_device_meshes(self, descriptors, colliders, device, *, staged=False):
        """Retarget staged mesh descriptors to the selected runtime device.

        Admission gathers evaluated geometry on CPU.  Only the committed
        replacement may allocate CUDA BVHs, and this owner keeps bindings so
        :meth:`clear` can break every descriptor reference before the CUDA
        allocator pool is flushed. The private evaluation recipe uses staged
        registration; ordinary callers end staging and build the real BVHs.
        """
        import warp as wp

        self.stage_meshes = bool(staged)
        device = str(device)
        replacements = {}
        for entry in self._evaluated_mesh_cache.values():
            previous = entry.get("mesh")
            # While staging, a same-device call only registers consumers.
            if (entry.get("device") == device and previous is not None
                    and (self.stage_meshes
                         or not isinstance(previous, StagedMesh))):
                continue
            points = wp.array(
                entry["vertices"], dtype=wp.vec3, device=device)
            indices = wp.array(
                entry["triangles"].reshape(-1), dtype=wp.int32, device=device)
            mesh = wp.Mesh(points=points, indices=indices)
            if previous is not None:
                replacements[id(previous)] = mesh
            entry["mesh"] = mesh
            entry["device"] = device

        consumers = []
        for consumer in tuple(descriptors) + tuple(colliders):
            previous = getattr(consumer, "mesh", None)
            replacement = replacements.get(id(previous))
            if replacement is not None:
                consumer.mesh = replacement
            if getattr(consumer, "mesh", None) is not None:
                consumers.append(consumer)
        self._mesh_consumers = consumers
        self.device = device
        return len({id(consumer.mesh) for consumer in consumers})

    def export_collider_history(self, frame):
        """Collider motion samples as they stood before ``frame`` was evaluated.

        A solver replaced mid-frame needs them so the repeated frame computes
        the same collider velocities; evaluating ``frame`` again from its own
        sample would give zero.
        """
        frame = int(frame)

        def before(current, earlier):
            history = {}
            for identity, (value, sample_frame) in current.items():
                if int(sample_frame) == frame:
                    value = earlier.get(identity)
                    if value is None:
                        continue
                    history[identity] = value
                else:
                    history[identity] = (value, sample_frame)
            return history

        return dict(
            position=before(self._collider_prev, self._collider_prev_before),
            rotation=before(
                self._collider_rotation_prev,
                self._collider_rotation_prev_before))

    def restore_collider_history(self, history):
        self._collider_prev = dict(history.get("position", {}))
        self._collider_rotation_prev = dict(history.get("rotation", {}))

    def object_velocity(self, obj, scene):
        fps = scene.render.fps / scene.render.fps_base
        current = np.array(obj.matrix_world.translation)
        identity = _object_identity(obj)
        previous = self._collider_prev.get(identity)
        frame = scene.frame_current
        if previous is not None and previous[1] != frame:
            self._collider_prev_before[identity] = previous
        self._collider_prev[identity] = (current, frame)
        if previous is None or frame <= previous[1]:
            return (0.0, 0.0, 0.0)
        dt = (frame - previous[1]) / fps
        if dt == 0:
            return (0.0, 0.0, 0.0)
        return tuple(float(value) for value in (current - previous[0]) / dt)

    def object_angular_velocity(self, obj, scene):
        fps = scene.render.fps / scene.render.fps_base
        current = obj.matrix_world.to_quaternion()
        identity = _object_identity(obj)
        previous = self._collider_rotation_prev.get(identity)
        frame = scene.frame_current
        if previous is not None and previous[1] != frame:
            self._collider_rotation_prev_before[identity] = previous
        self._collider_rotation_prev[identity] = (current.copy(), frame)
        if previous is None or frame <= previous[1]:
            return (0.0, 0.0, 0.0)
        dt = (frame - previous[1]) / fps
        # The solver consumes omega in world space (k_rasterize_collider_material
        # and _update_moving_colliders), so take the world-frame delta
        # current * conj(prev). rotation_difference is conj(prev) * current,
        # the delta in the previous body frame: for a tilted collider its axis
        # is rotated away from the true spin axis.
        delta = current @ previous[0].conjugated()
        # The product carries no hemisphere normalization, and Quaternion.angle
        # is 2 * acos(w) over [0, 2 * pi] rather than the shortest arc.
        # matrix_world.to_quaternion() hands back
        # the canonical w >= 0 representative, so consecutive samples straddling
        # a half-turn (where w = cos(z / 2) changes sign) land in opposite
        # hemispheres and the delta comes back negated -- the long way round,
        # with a flipped axis.  Pick the antipode, which is the same rotation
        # expressed as the shortest arc.
        if delta.w < 0.0:
            delta.negate()
        scale = float(delta.angle) / dt
        axis = delta.axis
        return (float(axis.x) * scale, float(axis.y) * scale, float(axis.z) * scale)

    def gather_sources(self, scene, depsgraph=None, *, capture_first_mesh=True,
                       sync_generation=None):
        import bpy
        from ..sim.enums import (BlendMode, MeshEvaluationMode,
                                 MeshSinkRegionMode, MeshSourceRegion,
                                 SourceEmissionMode, SourceEvaluationCadence,
                                 SourceGeometryMode, SourceShapeForceType,
                                 SourceShapeShape, SourceShapeSourceMode,
                                 SourceShapeType)
        from ..sim.solver import SourceShapeDesc

        sync_generation = sync_generation or self.begin_sync()
        descriptors, source_cache_keys = [], set()
        for obj in scene.objects:
            pg = getattr(obj, "fluidsim", None)
            role = getattr(pg, "role", "NONE") if pg is not None else "NONE"
            legacy_field = (role == "SOURCE"
                            and getattr(pg, "source_mode", "PARTICLES") == "FIELD")
            schema_version = int(getattr(pg, "source_ui_schema_version", 0) or 0)
            if schema_version >= 3:
                source_region = getattr(pg, "source_region_kind", "ANALYTIC")
                sink_region = getattr(pg, "sink_region_kind", "ANALYTIC")
            else:
                source_region, sink_region = legacy_region_kinds(pg)
            direct_plan_role = (legacy_field or role == "FIELD"
                                or (role == "SOURCE" and source_region in {"POINTS", "VOLUME_GRID"})
                                or (role == "SINK" and sink_region == "VOLUME_GRID"))
            if (pg is None or role not in {"SOURCE", "SINK", "FORCE", "FIELD"}
                    or not pg.enabled or obj.hide_viewport or direct_plan_role):
                continue
            geometry_mode = (SourceGeometryMode.MESH.name
                             if ((role == "SOURCE" and source_region in {"MESH_SOLID", "MESH_SHELL"})
                                 or (role == "SINK" and sink_region in {"MESH_SOLID", "MESH_SHELL"}))
                             else SourceGeometryMode.ANALYTIC.name)
            use_mesh = (geometry_mode == SourceGeometryMode.MESH.name
                        and role in {"SOURCE", "SINK"})
            if use_mesh:
                from ..sim.sourcing import MeshSourceDesc
                desc = MeshSourceDesc()
            else:
                desc = SourceShapeDesc()
            if not use_mesh:
                desc.shape = SourceShapeShape[pg.shape]
            desc.stype = (SourceShapeType.SINK if pg.role == "SINK"
                          else SourceShapeType.SOURCE)
            desc.mode = SourceShapeSourceMode[pg.source_mode]
            location = obj.matrix_world.to_translation()
            rotation = obj.matrix_world.to_quaternion()
            if not use_mesh:
                desc.position = (location.x, location.y, location.z)
                desc.rotation = (rotation.x, rotation.y, rotation.z, rotation.w)
                dimensions = obj.dimensions
                desc.half_extents = tuple(max(v, 1.0e-4) / 2 for v in
                                          (dimensions.x, dimensions.y, dimensions.z))
                desc.radius = max(dimensions.x, dimensions.y, dimensions.z) / 2
                desc.height = max(dimensions.z, 1.0e-4) / 2
                desc.feather = pg.feather
            velocity = tuple(pg.initial_velocity)
            if pg.use_object_velocity:
                velocity = tuple(a + b for a, b in zip(
                    velocity, self.object_velocity(obj, scene)))
            desc.velocity = velocity
            desc.blend_mode = BlendMode[pg.blend_mode]
            desc.emit_rate = float(_effective_source_target(scene, pg))
            desc.emission_mode = SourceEmissionMode[pg.emission_mode]
            runtime_pointer = _object_identity(obj)
            desc.source_id = persistent_source_key(obj)
            desc.runtime_source_key = (
                f"session:{self._session_generation}:object:{runtime_pointer}")
            desc.temperature = pg.temperature
            desc.viscosity = pg.viscosity
            desc.density = pg.density
            desc.color = tuple(float(value) for value in getattr(
                pg, "source_color", (0.1, 0.45, 1.0, 1.0)))
            desc.use_lifespan = pg.use_lifespan
            desc.life_min = pg.life_min
            desc.life_max = pg.life_max
            if use_mesh:
                depsgraph = depsgraph or bpy.context.evaluated_depsgraph_get()
                mesh_obj = getattr(pg, "mesh_object", None) or obj
                if (getattr(mesh_obj, "type", None) != "MESH"
                        or not _scene_contains_object(scene, mesh_obj)):
                    _set_mesh_error(
                        pg, "Mesh geometry requires a mesh object in this scene")
                    continue
                evaluation_mode = getattr(
                    pg, "mesh_evaluation_mode",
                    MeshEvaluationMode.FIRST_SIM_FRAME.name)
                cache_key = (("FROZEN_SOURCE_MESH", persistent_source_key(obj),
                              persistent_source_key(mesh_obj))
                             if evaluation_mode == MeshEvaluationMode.FIRST_SIM_FRAME.name
                             else ("EVALUATED_MESH", _object_identity(mesh_obj), evaluation_mode))
                source_cache_keys.add(cache_key)
                entry = self._evaluated_mesh_cache.get(cache_key)
                if entry is None and evaluation_mode == MeshEvaluationMode.FIRST_SIM_FRAME.name:
                    # Owners that reference one frozen mesh share its upload.
                    entry = next((value for key, value in self._evaluated_mesh_cache.items()
                                  if key[0] == "FROZEN_SOURCE_MESH" and key[2] == cache_key[2]), None)
                    if entry is not None:
                        self._evaluated_mesh_cache[cache_key] = entry
                if (entry is None
                        and evaluation_mode == MeshEvaluationMode.FIRST_SIM_FRAME.name
                        and not capture_first_mesh):
                    _set_mesh_error(pg, "")
                    continue
                if (entry is None
                        or evaluation_mode == MeshEvaluationMode.EVERY_SIM_FRAME.name):
                    force_refresh = (
                        evaluation_mode == MeshEvaluationMode.EVERY_SIM_FRAME.name
                        and (entry is None
                             or entry.get("sync_generation") != sync_generation))
                    entry, error = self._evaluated_mesh(
                        mesh_obj, depsgraph, cache_key,
                        force_refresh=force_refresh,
                        sync_generation=sync_generation)
                    if entry is None:
                        self._evaluated_mesh_cache.pop(cache_key, None)
                        _set_mesh_error(pg, error)
                        continue
                desc.mesh = entry["mesh"]
                desc.vertices = np.array(entry["vertices"], copy=True, order="C")
                desc.triangles = np.array(entry["triangles"], copy=True, order="C")
                desc.source_region = int(
                    MeshSourceRegion.SOLID_VOLUME
                    if source_region == "MESH_SOLID"
                    else MeshSourceRegion.SURFACE_SHELL)
                desc.evaluation_cadence = int(
                    SourceEvaluationCadence.EVERY_SIM_FRAME
                    if evaluation_mode == MeshEvaluationMode.EVERY_SIM_FRAME.name
                    else SourceEvaluationCadence.FIRST_SIM_FRAME)
                desc.aabb_min = tuple(map(float, entry["aabb_min"]))
                desc.aabb_max = tuple(map(float, entry["aabb_max"]))
                desc.force_center = entry["force_center"]
                desc.surface_thickness = float(getattr(
                    pg, "mesh_surface_thickness", 0.0))
                desc.sink_region_mode = (
                    int(MeshSinkRegionMode.SURFACE)
                    if sink_region == "MESH_SHELL"
                    else int(MeshSinkRegionMode.SOLID)
                )
                solid_consumer = (
                    (pg.role == "SINK"
                     and desc.sink_region_mode == MeshSinkRegionMode.SOLID)
                    or (pg.role == "SOURCE"
                        and desc.source_region == MeshSourceRegion.SOLID_VOLUME))
                if solid_consumer and not _entry_is_watertight(entry):
                    label = "source" if pg.role == "SOURCE" else "sink"
                    _set_mesh_error(
                        pg, f"Solid mesh {label} requires a watertight mesh")
                    continue
                _set_mesh_error(pg, "")
            else:
                _set_mesh_error(pg, "")
            if pg.role == "FORCE":
                desc.mode = SourceShapeSourceMode.FIELD
                desc.emit_rate = 0.0
            desc.force_type = SourceShapeForceType[pg.force_type]
            desc.force_strength = pg.force_strength
            desc.force_dir = tuple(pg.force_direction)
            descriptors.append(desc)
        self._source_mesh_cache_keys = source_cache_keys
        self._prune_evaluated_mesh_cache()
        return descriptors

    def _runtime_source_key(self, obj):
        return f"session:{self._session_generation}:object:{_object_identity(obj)}"

    @staticmethod
    def _analytic_placement(obj):
        """The frame-dependent part of an analytic region: the object's pose."""
        location = obj.matrix_world.to_translation()
        rotation = obj.matrix_world.to_quaternion()
        dimensions = obj.dimensions
        return dict(
            position=(location.x, location.y, location.z),
            rotation=(rotation.x, rotation.y, rotation.z, rotation.w),
            half_extents=tuple(max(float(v), 1.0e-4) / 2.0 for v in
                               (dimensions.x, dimensions.y, dimensions.z)),
            radius=max(float(dimensions.x), float(dimensions.y),
                       float(dimensions.z)) / 2.0,
            height=max(float(dimensions.z), 1.0e-4) / 2.0,
        )

    @classmethod
    def _analytic_region_plan(cls, obj, pg, *, placement=None):
        from ..sim.enums import SourceShapeShape
        from ..sim.source_regions import AnalyticRegionPlan

        placement = cls._analytic_placement(obj) if placement is None else placement
        return AnalyticRegionPlan(
            shape=SourceShapeShape[pg.shape],
            feather=float(pg.feather),
            **placement,
        )

    @staticmethod
    def _volume_input_object(obj, pg):
        return getattr(pg, "volume_input_object", None) or obj

    @classmethod
    def _volume_placement(cls, obj, pg):
        """The frame-dependent part of a volume region: VDB path and transform.

        An animated VDB sequence reports a different ``frame_filepath`` on
        every frame, and the object may be animated as well.
        """
        import bpy

        volume_obj = cls._volume_input_object(obj, pg)
        if getattr(volume_obj, "type", None) != "VOLUME":
            raise ValueError("Choose a Blender Volume object")
        data = getattr(volume_obj, "data", None)
        grids = getattr(data, "grids", None)
        filepath = (getattr(grids, "frame_filepath", "")
                    or getattr(data, "filepath", ""))
        filepath = bpy.path.abspath(filepath) if filepath else ""
        if not filepath:
            raise ValueError("The selected Volume has no VDB filepath")
        return (filepath, tuple(float(value) for value in
                                np.asarray(volume_obj.matrix_world).reshape(-1)))

    @classmethod
    def _volume_region_plan(cls, obj, pg, *, include_field_payload=False,
                            placement=None):
        from ..sim.source_regions import VolumeRegionPlan

        filepath, transform = (cls._volume_placement(obj, pg)
                               if placement is None else placement)
        use_sdf = getattr(pg, "volume_grid_type", "FOG") == "SDF"
        scalar_grid = (getattr(pg, "volume_scalar_grid", "")
                       if include_field_payload else "")
        vector_grid = (getattr(pg, "volume_vector_grid", "")
                       if include_field_payload else "")
        vector_x = (getattr(pg, "volume_vector_x_grid", "")
                    if include_field_payload and not vector_grid else "")
        vector_y = (getattr(pg, "volume_vector_y_grid", "")
                    if include_field_payload and not vector_grid else "")
        vector_z = (getattr(pg, "volume_vector_z_grid", "")
                    if include_field_payload and not vector_grid else "")
        return VolumeRegionPlan(
            filepath=filepath,
            mask_grid="" if use_sdf else getattr(pg, "volume_mask_grid", "density"),
            sdf_grid=getattr(pg, "volume_sdf_grid", "surface") if use_sdf else "",
            scalar_grid=scalar_grid,
            vector_grid=vector_grid,
            vector_x_grid=vector_x,
            vector_y_grid=vector_y,
            vector_z_grid=vector_z,
            transform=transform,
            fog_threshold=float(getattr(pg, "volume_fog_threshold", 0.0)),
        )

    def _native_plan_input(self, cache_key, frozen, capture):
        """Return one native plan's frame-dependent input.

        ``mesh_evaluation_mode`` is the evaluation cadence of every source
        input, not only of meshes. With First Sim Frame the input (point
        coordinates, VDB path and transform, or field placement) is captured
        the first time it is gathered and kept until ``clear()``, which
        Initialize/Reset/load perform. Re-gathering it every frame, as before,
        changed the compiler cache key, so a "first frame" plan recompiled and
        followed the animation. A failed capture stores nothing and retries.
        """
        self._native_plan_keys.add(cache_key)
        if not frozen:
            self._native_plan_inputs.pop(cache_key, None)
            return capture()
        entry = self._native_plan_inputs.get(cache_key)
        if entry is None:
            entry = capture()
            if cache_key[1] == "VOLUME" and Path(entry[0]).is_file():
                from ..io.cache_schema import sha256_file
                self._frozen_volume_hashes[cache_key] = sha256_file(entry[0])
            self._native_plan_inputs[cache_key] = entry
        return entry

    def _prune_native_plan_inputs(self):
        for cache_key in list(self._native_plan_inputs):
            if cache_key not in self._native_plan_keys:
                del self._native_plan_inputs[cache_key]
                self._frozen_volume_hashes.pop(cache_key, None)
        for cache_key in list(self._native_plan_regions):
            if cache_key not in self._native_plan_keys:
                del self._native_plan_regions[cache_key]

    def gather_source_plans(self, scene, depsgraph=None):
        """Translate P3-only Point/Volume/Field workflows to frozen plans.

        Legacy analytic/mesh/sink/force descriptors remain owned by
        :meth:`gather_sources`; this method returns only workflows that have no
        legacy descriptor representation.
        """
        from . import sources as source_inputs
        from ..sim.enums import (
            BlendMode, SourceEmissionMode, SourceEvaluationCadence,
            SourceLifecycle, SourceOperation, SourcePayloadKind,
        )
        from ..sim.source_regions import (
            ActivationPlan, BlendPlan, PayloadPlan, PointRegionPlan,
            SourceKey, SourcePlan,
        )

        depsgraph = depsgraph or __import__("bpy").context.evaluated_depsgraph_get()
        plans = []
        self._native_plan_keys = set()
        for obj in scene.objects:
            pg = getattr(obj, "fluidsim", None)
            if pg is None or not getattr(pg, "enabled", False) or obj.hide_viewport:
                continue
            if not uses_native_source_plan(pg):
                continue
            role = getattr(pg, "role", "NONE")
            schema_version = int(getattr(pg, "source_ui_schema_version", 0) or 0)
            source_region = (getattr(pg, "source_region_kind", "ANALYTIC")
                             if schema_version >= 3 else "ANALYTIC")
            sink_region = (getattr(pg, "sink_region_kind", "ANALYTIC")
                           if schema_version >= 3 else "ANALYTIC")
            _set_source_status(pg)
            identity = persistent_source_key(obj)
            key = SourceKey(identity)
            frozen = (getattr(pg, "mesh_evaluation_mode", "FIRST_SIM_FRAME")
                      != "EVERY_SIM_FRAME")
            cadence = (SourceEvaluationCadence.FIRST_SIM_FRAME if frozen
                       else SourceEvaluationCadence.EVERY_SIM_FRAME)
            volume_key = (identity, "VOLUME", persistent_source_key(
                self._volume_input_object(obj, pg)))

            def volume_placement(obj=obj, pg=pg, volume_key=volume_key):
                return self._native_plan_input(
                    volume_key, frozen,
                    lambda: self._volume_placement(obj, pg))

            try:
                if role == "SOURCE" and source_region == "POINTS":
                    point_obj = getattr(pg, "point_input_object", None) or obj
                    point_key = (identity, "POINTS", persistent_source_key(point_obj))

                    def capture_points(point_obj=point_obj):
                        positions = np.array(
                            source_inputs.object_points_world(point_obj, depsgraph),
                            dtype=np.float32, copy=True)
                        if not len(positions):
                            raise ValueError(
                                "Point input must provide mesh vertices, PointCloud points, or a particle system")
                        positions.setflags(write=False)
                        return positions

                    positions = self._native_plan_input(point_key, frozen, capture_points)
                    direct = getattr(pg, "point_source_representation", "DIRECT_APPEND") == "DIRECT_APPEND"
                    radius = 0.0 if direct else float(
                        getattr(pg, "point_rasterize_radius", 0.1))
                    reused = self._native_plan_regions.get(point_key) if frozen else None
                    if (reused is not None and reused[0] is positions
                            and reused[1] == radius):
                        # Same frozen object: the compiler's digest memo hits.
                        region = reused[2]
                    else:
                        region = PointRegionPlan(positions, rasterize_radius=radius)
                        if frozen:
                            self._native_plan_regions[point_key] = (
                                positions, radius, region)
                    lifecycle = (SourceLifecycle.DIRECT_APPEND if direct else
                                 (SourceLifecycle.ONCE
                                  if pg.emission_mode == SourceEmissionMode.INITIAL_FILL.name
                                  else SourceLifecycle.TOP_UP))
                    operation = SourceOperation.LIQUID
                    payload_kind = SourcePayloadKind.LIQUID_ATTRIBUTES
                elif role == "SOURCE" and source_region == "VOLUME_GRID":
                    region = self._volume_region_plan(
                        obj, pg, placement=volume_placement())
                    lifecycle = (SourceLifecycle.ONCE
                                 if pg.emission_mode == SourceEmissionMode.INITIAL_FILL.name
                                 else SourceLifecycle.TOP_UP)
                    operation = SourceOperation.LIQUID
                    payload_kind = SourcePayloadKind.LIQUID_ATTRIBUTES
                elif role == "SINK" and sink_region == "VOLUME_GRID":
                    region = self._volume_region_plan(
                        obj, pg, placement=volume_placement())
                    lifecycle = SourceLifecycle.EVERY_FRAME
                    operation = SourceOperation.SINK
                    payload_kind = SourcePayloadKind.MASK
                else:
                    operation_name = getattr(pg, "field_operation", "PRESSURE")
                    operation = {
                        "PRESSURE": SourceOperation.PRESSURE,
                        "SCALAR": SourceOperation.SCALAR_FIELD,
                        "VECTOR": SourceOperation.VECTOR_FIELD,
                        "STAGGERED_VELOCITY": SourceOperation.STAGGERED_VELOCITY,
                    }[operation_name]
                    use_volume = (getattr(pg, "field_region_kind", "ANALYTIC") == "VOLUME_GRID"
                                  or getattr(pg, "field_value_source", "CONSTANT") == "VOLUME_GRID")
                    region = (self._volume_region_plan(
                        obj, pg, include_field_payload=True,
                        placement=volume_placement()) if use_volume
                        else self._analytic_region_plan(
                            obj, pg, placement=self._native_plan_input(
                                (identity, "ANALYTIC", persistent_source_key(obj)),
                                frozen, lambda: self._analytic_placement(obj))))
                    lifecycle = SourceLifecycle.EVERY_FRAME
                    payload_kind = {
                        SourceOperation.PRESSURE: SourcePayloadKind.PRESSURE,
                        SourceOperation.SCALAR_FIELD: SourcePayloadKind.SCALAR,
                        SourceOperation.VECTOR_FIELD: SourcePayloadKind.VECTOR,
                        SourceOperation.STAGGERED_VELOCITY: SourcePayloadKind.STAGGERED_VECTOR,
                    }[operation]
                velocity = tuple(float(value) for value in pg.initial_velocity)
                if getattr(pg, "use_object_velocity", False):
                    velocity = tuple(a + b for a, b in zip(
                        velocity, self.object_velocity(obj, scene)))
                payload = PayloadPlan(
                    kind=payload_kind,
                    velocity=velocity,
                    pressure=float(getattr(pg, "field_scalar_value", 1.0)),
                    scalar=float(getattr(pg, "field_scalar_value", 1.0)),
                    vector=tuple(float(value) for value in getattr(
                        pg, "field_vector_value", (0.0, 0.0, 0.0))),
                    temperature=float(pg.temperature),
                    viscosity=float(pg.viscosity), density=float(pg.density),
                    color=tuple(float(value) for value in getattr(
                        pg, "source_color", (0.1, 0.45, 1.0, 1.0))),
                    source_id=stable_source_id(persistent_source_key(obj)),
                    lifespan=((float(pg.life_min) + float(pg.life_max)) * 0.5
                              if pg.use_lifespan else 0.0),
                    use_lifespan=bool(pg.use_lifespan),
                    target_particles_per_voxel=float(
                        _effective_source_target(scene, pg)),
                )
                plans.append(SourcePlan(
                    key, operation, lifecycle, cadence, region, payload,
                    ActivationPlan(enabled=bool(pg.enabled)),
                    BlendPlan(mode=BlendMode[pg.blend_mode], amount=float(
                        getattr(pg, "field_amount", 1.0))),
                ))
            except Exception as exc:
                _set_source_status(pg, "ERROR", "SOURCE_INPUT_INVALID", str(exc))
        self._prune_native_plan_inputs()
        return plans

    def update_source_status(self, scene, diagnostics, apply_result=None):
        """Copy compiler/runtime results to bounded RNA status snapshots.

        Runs after every live step, so it visits only simulation inputs (a
        tagged role or an auto-injected seed: every Blender object carries a
        FluidSim group) and writes a status field only when its value changes.
        """
        objects = {}
        status = {}
        for obj in scene.objects:
            pg = getattr(obj, "fluidsim", None)
            if pg is None or not _feeds_simulation(pg):
                continue
            objects[self._runtime_source_key(obj)] = pg
            objects[persistent_source_key(obj)] = pg
            current = _source_status_values(pg)
            if current["source_status_code"] == "SOURCE_INPUT_INVALID":
                # Set while gathering inputs this step; keep its message.
                cleared = dict(current)
            else:
                cleared = dict.fromkeys(_SOURCE_STATUS_TEXT, "")
            cleared["source_status_emitted"] = 0
            cleared["source_status_capacity_limited"] = False
            status[id(pg)] = (pg, cleared)
        for diagnostic in diagnostics or ():
            pg = objects.get(str(getattr(diagnostic, "stable_id", "")))
            if pg is not None:
                status[id(pg)][1].update(
                    source_status_severity=str(getattr(diagnostic, "severity", "")),
                    source_status_code=str(getattr(diagnostic, "code", "")),
                    source_status_message=str(getattr(diagnostic, "message", "")))
        if apply_result:
            # SourcePipeline currently reports one aggregate transaction. It is
            # truthful to attribute that count only when exactly one liquid
            # source is active; broadcasting it to every source/field panel
            # would present scene-global telemetry as per-object truth.
            active_liquid = [pg for pg, _values in status.values()
                             if getattr(pg, "role", "NONE") == "SOURCE"
                             and getattr(pg, "source_mode", "PARTICLES") != "FIELD"
                             and getattr(pg, "enabled", False)]
            if len(active_liquid) == 1:
                status[id(active_liquid[0])][1].update(
                    source_status_emitted=int(apply_result.get("emitted", 0)),
                    source_status_capacity_limited=bool(
                        apply_result.get("capacity_limited", False)))
        for pg, values in status.values():
            _write_changed_status(pg, values)

    def gather_force_fields(self, scene, depsgraph=None):
        """Translate native Blender force-field objects into GPU proxies."""
        from ..sim.enums import (
            BlenderForceFieldShape,
            BlenderForceFieldType,
            BlenderTextureForceMode,
        )
        from ..sim.solver import ForceFieldDesc

        force_types = {
            "WIND": BlenderForceFieldType.WIND,
            "FORCE": BlenderForceFieldType.FORCE,
            "VORTEX": BlenderForceFieldType.VORTEX,
            "MAGNET": BlenderForceFieldType.MAGNETIC,
            "HARMONIC": BlenderForceFieldType.HARMONIC,
            "CHARGE": BlenderForceFieldType.CHARGE,
            "LENNARDJ": BlenderForceFieldType.LENNARD_JONES,
            "TEXTURE": BlenderForceFieldType.TEXTURE,
            "GUIDE": BlenderForceFieldType.CURVE_GUIDE,
            "BOID": BlenderForceFieldType.BOID,
            "TURBULENCE": BlenderForceFieldType.TURBULENCE,
            "DRAG": BlenderForceFieldType.DRAG,
            "FLUID_FLOW": BlenderForceFieldType.FLUID_FLOW,
        }
        shapes = {
            "POINT": BlenderForceFieldShape.POINT,
            "LINE": BlenderForceFieldShape.LINE,
            "PLANE": BlenderForceFieldShape.PLANE,
            "SURFACE": BlenderForceFieldShape.SURFACE,
            "EVERY_POINT": BlenderForceFieldShape.EVERY_POINT,
        }
        texture_modes = {
            "RGB": BlenderTextureForceMode.RGB,
            "GRAD": BlenderTextureForceMode.GRADIENT,
            "GRADIENT": BlenderTextureForceMode.GRADIENT,
            "CURL": BlenderTextureForceMode.CURL,
        }
        descriptors = []
        for obj in scene.objects:
            field = getattr(obj, "field", None)
            field_type = getattr(field, "type", "NONE")
            force_type = force_types.get(field_type)
            if (force_type is None or obj.hide_viewport
                    or not getattr(field, "apply_to_location", True)):
                continue
            strength = float(getattr(field, "strength", 0.0))
            linear_drag = float(getattr(field, "linear_drag", strength))
            quadratic_drag = float(getattr(field, "quadratic_drag", 0.0))
            texture = getattr(field, "texture", None)
            if (strength == 0.0
                    and not (field_type == "DRAG"
                             and (linear_drag != 0.0 or quadratic_drag != 0.0))
                    and field_type not in {"GUIDE", "BOID"}):
                continue
            if field_type == "TEXTURE" and texture is None:
                continue
            matrix = np.asarray(obj.matrix_world, dtype=np.float64)
            direction = _normalized_axis(matrix)
            use_max = bool(getattr(field, "use_max_distance", False))
            max_distance = max(0.0, float(getattr(field, "distance_max", 0.0)))
            if use_max and max_distance == 0.0:
                continue
            min_distance = (max(0.0, float(getattr(
                field, "distance_min", 0.0)))
                if getattr(field, "use_min_distance", False) else 0.0)
            object_scale = np.linalg.norm(matrix[:3, :3], axis=0)
            size = abs(float(getattr(field, "size", 0.0)))
            if size < 1.0e-6:
                size = max(float(np.mean(object_scale)) * 0.25, 0.25)
            if field_type == "LENNARDJ" and min_distance > 0.0:
                size = min_distance

            source_velocity = direction
            source_object = getattr(field, "source_object", None)
            if source_object is not None:
                source_matrix = np.asarray(
                    getattr(source_object, "matrix_world", matrix),
                    dtype=np.float64)
                source_velocity = _normalized_axis(source_matrix)

            flags = 0
            if getattr(field, "use_global_coords", False):
                flags |= 1
            if getattr(field, "use_smoke_density", False):
                flags |= 2
            seed = int(getattr(field, "seed", 0))
            if texture is not None:
                seed += sum((index + 1) * ord(character)
                            for index, character in enumerate(
                                getattr(texture, "name", ""))) % 10007
            descriptors.append(ForceFieldDesc(
                force_type=force_type,
                shape=shapes.get(
                    getattr(field, "shape", "POINT"),
                    BlenderForceFieldShape.POINT),
                texture_mode=texture_modes.get(
                    getattr(field, "texture_mode", "RGB"),
                    BlenderTextureForceMode.RGB),
                flags=flags,
                seed=seed,
                center=tuple(float(value) for value in matrix[:3, 3]),
                direction=direction,
                source_velocity=source_velocity,
                guide_points=(_guide_control_points(obj, matrix, direction)
                              if field_type == "GUIDE" else ()),
                strength=strength,
                min_distance=min_distance,
                max_distance=max_distance if use_max else 0.0,
                falloff_power=max(
                    0.0, float(getattr(field, "falloff_power", 0.0))),
                flow=float(getattr(field, "flow", 0.0)),
                noise=max(0.0, float(getattr(field, "noise", 0.0))),
                size=size,
                rest_length=max(
                    0.0, float(getattr(field, "rest_length", 0.0))),
                damping=max(
                    0.0, float(getattr(field, "harmonic_damping", 0.0))),
                linear_drag=max(0.0, linear_drag),
                quadratic_drag=max(0.0, quadratic_drag),
                guide_minimum=max(
                    0.0, float(getattr(field, "guide_minimum", 0.0))),
                guide_free=max(
                    0.0, float(getattr(field, "guide_free", 0.0))),
                guide_clump=float(getattr(field, "guide_clump_amount", 0.0)),
            ))
        return descriptors

    def gather_colliders(self, scene, depsgraph=None, *, sync_generation=None):
        import bpy
        from ..sim import rigid_scene
        from ..sim.enums import MeshEvaluationMode
        from ..sim.solver import ColliderDesc
        from . import rigid_publication

        depsgraph = depsgraph or bpy.context.evaluated_depsgraph_get()
        sync_generation = sync_generation or self.begin_sync()
        descriptors, collider_cache_keys = [], set()
        objects = (o for o in scene.objects if getattr(o, "fluidsim", None)
                   and o.fluidsim.role == "COLLIDER" and o.fluidsim.enabled)
        for obj in objects:
            if obj.type != "MESH" or obj.hide_viewport:
                continue
            object_id = _object_identity(obj)
            dynamic = rigid_scene.is_dynamic_collider(obj)
            # A Static collider is captured once per lifecycle (Initialize /
            # Reset) and never re-read, so animating the object cannot move it.
            static = rigid_scene.is_static_collider(obj)
            cache_key = (
                "STATIC_MESH" if static else "EVALUATED_MESH",
                persistent_source_key(obj) if static else object_id,
                MeshEvaluationMode.FIRST_SIM_FRAME.name if static
                else MeshEvaluationMode.EVERY_SIM_FRAME.name)
            collider_cache_keys.add(cache_key)
            authored = (
                rigid_publication.authored_world(obj) if dynamic else None)
            entry = self._evaluated_mesh_cache.get(cache_key) if static else None
            if entry is not None and entry.get("mesh") is not None:
                error = ""
            else:
                entry, error = self._evaluated_mesh(
                    obj, depsgraph, cache_key, force_refresh=False,
                    sync_generation=sync_generation, strict_degenerate=False,
                    matrix_override=authored)
            if entry is None:
                self._evaluated_mesh_cache.pop(cache_key, None)
                _set_mesh_error(obj.fluidsim, error)
                continue
            _set_mesh_error(obj.fluidsim, "")
            warp_mesh = entry["mesh"]
            aabb_min, aabb_max = entry["aabb_min"], entry["aabb_max"]
            evaluated = obj.evaluated_get(depsgraph)
            matrix_world = authored if dynamic else evaluated.matrix_world
            desc = ColliderDesc()
            desc.mesh, desc.aabb_min, desc.aabb_max = warp_mesh, tuple(map(float, aabb_min)), tuple(map(float, aabb_max))
            if static:
                desc.center = tuple(entry["force_center"])
            else:
                center = matrix_world.translation
                desc.center = (center.x, center.y, center.z)
            desc.friction = float(obj.fluidsim.collider_friction)
            desc.restitution = float(obj.fluidsim.collider_restitution)
            desc.allow_height_fill = bool(obj.fluidsim.allow_height_fill)
            if dynamic:
                # The solver owns this body's motion; it starts from the
                # authored pose with the authored initial velocity.
                desc.dynamic = True
                desc.object_uid = persistent_source_key(obj)
                desc.density = float(obj.fluidsim.collider_density)
                desc.drag = float(obj.fluidsim.collider_drag)
                desc.initial_velocity = tuple(
                    float(v) for v in obj.fluidsim.collider_initial_velocity)
                desc.lock_axes = tuple(
                    bool(v) for v in obj.fluidsim.collider_lock_axes)
            elif not static and obj.fluidsim.transfer_velocity:
                desc.linear_velocity = self.object_velocity(evaluated, scene)
                desc.angular_velocity = self.object_angular_velocity(evaluated, scene)
            descriptors.append(desc)
        self._collider_mesh_cache_keys = collider_cache_keys
        self._prune_evaluated_mesh_cache()
        return descriptors

    def gather_height_source(self, scene, depsgraph=None):
        from ..sim.enums import SourceEmissionMode, SourceHeightBackMode
        from ..sim.solver import HeightSourceDesc

        fs = active_domain_settings(scene)
        if fs is None:
            return None
        if not fs.height_enabled:
            try:
                fs.height_error = ""
            except (AttributeError, TypeError):
                pass
            return None
        mode = getattr(fs, "height_back_mode", "FLAT")
        if mode not in (SourceHeightBackMode.FLAT.name, SourceHeightBackMode.PROFILE.name):
            # A 1.x file that saved the removed Infinite mode reads back as "".
            fs.height_error = "Choose a Back Mode: Flat, or Profile with an image"
            return None
        profile = None
        if mode == SourceHeightBackMode.PROFILE.name:
            image = getattr(fs, "height_profile_image", None)
            if image is None:
                fs.height_error = "Choose a grayscale Height Profile image"
                return None
            width, height = map(int, image.size[:2])
            if width < 2 or height < 2:
                fs.height_error = "Height Profile image must be at least 2 x 2 pixels"
                return None
            pixels = np.empty(width * height * 4, dtype=np.float32)
            foreach_get = getattr(image.pixels, "foreach_get", None)
            if callable(foreach_get):
                foreach_get(pixels)
            else:
                pixels[:] = np.asarray(image.pixels, dtype=np.float32)
            profile = _height_profile(
                pixels, width, height,
                float(getattr(fs, "height_profile_scale", 1.0)))
        fs.height_error = ""
        desc = HeightSourceDesc()
        desc.enabled = True
        desc.base_height = fs.height_base
        desc.back_mode = SourceHeightBackMode[mode]
        desc.profile = profile
        desc.velocity = tuple(fs.height_velocity)
        desc.emit_particles = fs.height_emit_particles
        # Match the source-occupancy path: emit density follows the Quality tier.
        from ..sim.quality_contract import scale_quality_value
        from .solver_settings import scene_quality_fidelity
        desc.emit_rate = scale_quality_value(
            "particles_per_voxel", float(fs.particles_per_voxel),
            scene_quality_fidelity(scene))
        desc.emission_mode = SourceEmissionMode[getattr(
            fs, "height_emission_mode",
            SourceEmissionMode.CONTINUOUS_INFLOW.name)]
        return desc
