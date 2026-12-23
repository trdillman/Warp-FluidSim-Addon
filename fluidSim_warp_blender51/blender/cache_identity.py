"""Blender adapter for persistent cache scene and source identities."""

from __future__ import annotations

import hashlib
from pathlib import Path, PureWindowsPath

import numpy as np

from ..io.cache import INPUT_IDENTITY_SCHEMA_VERSION as INPUT_IDENTITY_SCHEMA_VERSION

_HASHABLE_RNA_TYPES = frozenset({"BOOLEAN", "INT", "FLOAT", "STRING", "ENUM"})
_SOURCE_SIGNATURE_IGNORED_RNA = frozenset({
    "source_status_severity",
    "source_status_code",
    "source_status_message",
    "source_status_emitted",
    "source_status_capacity_limited",
    "mesh_error",
})


def _settings_record(scene) -> dict:
    from .solver_settings import build_settings

    settings = build_settings(scene)
    fields = getattr(type(settings), "__dataclass_fields__", None) or vars(settings)
    return {name: getattr(settings, name) for name in fields}


def _rna_record(group, *, ignored=frozenset()) -> dict:
    record = {}
    for name, prop in sorted(
        group.bl_rna.properties.items(),
        key=lambda item: item[0],
    ):
        if (
            name == "rna_type"
            or name in ignored
            or prop.type not in _HASHABLE_RNA_TYPES
        ):
            continue
        value = getattr(group, name)
        record[name] = tuple(value) if getattr(prop, "is_array", False) else value
    return record


def _matrix_record(matrix) -> tuple[tuple[float, ...], ...]:
    return tuple(tuple(float(component) for component in row) for row in matrix)


def _authored(obj):
    """World matrix as authored: published Dynamic collider poses are solver
    output, so they never change the scene identity."""
    from .rigid_publication import authored_world

    return authored_world(obj)


def _scene_object_records(scene) -> tuple[dict, ...]:
    records = []
    for obj in scene.objects:
        group = getattr(obj, "fluidsim", None)
        if group is None or group.role == "NONE":
            continue
        records.append({
            "name": obj.name,
            "properties": _rna_record(group),
            "matrix_world": tuple(tuple(row) for row in _authored(obj)),
            "vertex_count": len(
                getattr(getattr(obj, "data", None), "vertices", ())),
        })
    return tuple(records)


def scene_key(scene) -> str:
    """Return the legacy identity for settings and the tagged object roster."""
    from ..io.cache import scene_key_from_records

    return scene_key_from_records(
        _settings_record(scene), _scene_object_records(scene))


def _geometry_record(obj, depsgraph, *, point_input=False) -> dict:
    from .evaluated_geometry import EvaluatedGeometry

    geometry = EvaluatedGeometry(obj, depsgraph)
    evaluated = geometry.evaluated
    particle_systems = getattr(evaluated, "particle_systems", ())
    if point_input and particle_systems and len(particle_systems[0].particles):
        particles = particle_systems[0].particles
        coordinates = np.empty(len(particles) * 3, dtype=np.float32)
        particles.foreach_get("location", coordinates)
        return {"kind": "PARTICLES", "point_count": len(particles),
                "point_bytes": coordinates.tobytes()}
    if getattr(evaluated, "type", None) == "MESH":
        with geometry.mesh(data_fallback=True, tolerate_release_error=True) as mesh:
            vertices = getattr(mesh, "vertices", ())
            coords = np.empty(len(vertices) * 3, dtype=np.float32)
            if vertices:
                vertices.foreach_get("co", coords)
            return {
                "kind": "MESH",
                "vertex_count": len(vertices),
                "vertex_bytes": coords.tobytes(),
                "polygon_count": len(getattr(mesh, "polygons", ())),
                "topology": _mesh_topology(mesh),
            }
    data = getattr(evaluated, "data", None)
    points = getattr(data, "points", ())
    coordinates = np.empty(len(points) * 3, dtype=np.float32)
    if len(points):
        attributes = getattr(data, "attributes", None)
        position = attributes.get("position") if attributes is not None else None
        if position is not None:
            position.data.foreach_get("vector", coordinates)
        else:
            points.foreach_get("co", coordinates)
    return {
        "kind": getattr(evaluated, "type", ""),
        "point_count": len(points),
        "point_bytes": coordinates.tobytes(),
    }


def _mesh_topology(mesh):
    """Copy the evaluated triangles before the temporary mesh is released."""
    if hasattr(mesh, "calc_loop_triangles"):
        mesh.calc_loop_triangles()
        triangles = mesh.loop_triangles
        indices = np.empty(len(triangles) * 3, dtype=np.int32)
        triangles.foreach_get("vertices", indices)
        return indices.tobytes()
    # Data-only adapters retain polygon boundaries as well as connectivity.
    return tuple(tuple(int(index) for index in polygon.vertices)
                 for polygon in getattr(mesh, "polygons", ()))


def _library_name(obj) -> str:
    """File name of the linked library, without its machine-specific folder."""
    filepath = str(getattr(getattr(obj, "library", None), "filepath", "") or "")
    # Blender's "//" (relative to the .blend) would parse as a UNC share.
    return PureWindowsPath(filepath.removeprefix("//")).name


def _volume_record(obj):
    data = obj.data
    grids = getattr(data, "grids", None)
    path = str(getattr(grids, "frame_filepath", "") or data.filepath)
    try:
        import bpy
        path = bpy.path.abspath(path, library=getattr(obj, "library", None))
    except ImportError:
        path = str(Path(path).resolve())
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    # The absolute path is deliberately not part of the identity: it differs
    # between machines and drives, while the content hash already says which
    # file was consumed. Hashing it made a moved project refuse to resume.
    return {
        "content_sha256": digest.hexdigest(),
        "sequence": {name: getattr(data, name, None) for name in
                     ("is_sequence", "frame_start", "frame_duration", "frame_offset", "sequence_mode")},
    }


def _dependencies(obj, group, depsgraph, *, seed_only=False):
    from .scene_inputs import legacy_region_kinds, persistent_source_key

    refs = []
    role = "NONE" if seed_only else getattr(group, "role", "NONE")
    source_kind = getattr(group, "source_region_kind", "ANALYTIC")
    sink_kind = getattr(group, "sink_region_kind", "ANALYTIC")
    if int(getattr(group, "source_ui_schema_version", 0) or 0) < 3:
        source_kind, sink_kind = legacy_region_kinds(group)
    field_kind = getattr(group, "field_region_kind", "ANALYTIC")
    field_volume = (field_kind == "VOLUME_GRID"
                    or getattr(group, "field_value_source", "CONSTANT") == "VOLUME_GRID")
    # Native source regions take precedence over the legacy SOURCE/FIELD mode,
    # exactly as gather_source_plans selects its consumed input.
    field_input = (role == "FIELD" or (
        role == "SOURCE" and getattr(group, "source_mode", "PARTICLES") == "FIELD"
        and source_kind not in {"POINTS", "VOLUME_GRID"}))
    if ((role == "SOURCE" and source_kind == "VOLUME_GRID")
            or (role == "SINK" and sink_kind == "VOLUME_GRID")
            or (field_input and field_volume)):
        refs.append(("volume", getattr(group, "volume_input_object", None) or obj))
    elif role == "SOURCE" and source_kind == "POINTS":
        refs.append(("points", getattr(group, "point_input_object", None) or obj))
    elif ((role == "SOURCE" and source_kind in {"MESH_SOLID", "MESH_SHELL"})
          or (role == "SINK" and sink_kind in {"MESH_SOLID", "MESH_SHELL"})
          or (role in {"SOURCE", "SINK"}
              and getattr(group, "geometry_mode", "ANALYTIC") == "MESH")):
        refs.append(("mesh", getattr(group, "mesh_object", None) or obj))
    if getattr(group, "enabled", False) and getattr(group, "auto_inject_seed", False):
        refs.append(("points", obj))
    records = []
    for kind, ref in refs:
        record = {
            "kind": kind, "identity": persistent_source_key(ref),
            "matrix_world": _matrix_record(_authored(ref)),
        }
        if kind == "volume":
            record["payload"] = _volume_record(ref)
        else:
            record["payload"] = _geometry_record(ref, depsgraph, point_input=kind == "points")
        records.append(record)
    return tuple(records)


def _height_source_record(scene):
    """Follow the designated object owner used by gather_height_source."""
    from .scene_access import active_domain_object, active_domain_settings
    from .scene_inputs import persistent_source_key

    domain = active_domain_settings(scene)
    if (not getattr(domain, "height_enabled", False)
            or getattr(domain, "height_back_mode", "FLAT") != "PROFILE"):
        return None
    image = getattr(domain, "height_profile_image", None)
    if image is None:
        return None
    from .scene_inputs import _height_profile

    width, height = map(int, image.size[:2])
    if width < 2 or height < 2:
        return None
    pixels = np.empty(width * height * 4, dtype=np.float32)
    if hasattr(image.pixels, "foreach_get"):
        image.pixels.foreach_get(pixels)
    else:
        pixels[:] = image.pixels
    profile = _height_profile(
        pixels, width, height, float(getattr(domain, "height_profile_scale", 1.0)))
    obj = active_domain_object(scene)
    return {
        "identity": persistent_source_key(obj) + ":height-profile",
        "name_full": obj.name_full, "library": "", "role": "HEIGHT_PROFILE",
        "properties": {}, "matrix_world": (),
        "geometry": {"kind": "HEIGHT_PROFILE", "point_count": 0, "profile": profile},
    }


def _native_force_record(obj):
    """Only native Blender fields admitted by SceneInputs affect identity."""
    from .scene_inputs import _guide_control_points, _normalized_axis, persistent_source_key

    field = getattr(obj, "field", None)
    kind = getattr(field, "type", "NONE")
    supported = {"WIND", "FORCE", "VORTEX", "MAGNET", "HARMONIC", "CHARGE",
                 "LENNARDJ", "TEXTURE", "GUIDE", "BOID", "TURBULENCE", "DRAG", "FLUID_FLOW"}
    if (kind not in supported or getattr(obj, "hide_viewport", False)
            or not getattr(field, "apply_to_location", True)):
        return None
    strength = float(getattr(field, "strength", 0.0))
    drag = float(getattr(field, "linear_drag", strength))
    quadratic = float(getattr(field, "quadratic_drag", 0.0))
    texture = getattr(field, "texture", None)
    if (strength == 0.0 and kind not in {"GUIDE", "BOID"}
            and not (kind == "DRAG" and (drag != 0.0 or quadratic != 0.0))):
        return None
    if kind == "TEXTURE" and texture is None:
        return None
    if (getattr(field, "use_max_distance", False)
            and float(getattr(field, "distance_max", 0.0)) <= 0.0):
        return None
    matrix = np.asarray(obj.matrix_world, dtype=np.float64)
    payload = {name: getattr(field, name, None) for name in (
        "type", "shape", "texture_mode", "use_global_coords", "use_smoke_density",
        "seed", "strength", "use_min_distance", "distance_min", "use_max_distance",
        "distance_max", "falloff_power", "flow", "noise", "size", "rest_length",
        "harmonic_damping", "linear_drag", "quadratic_drag", "guide_minimum",
        "guide_free", "guide_clump_amount")}
    payload["texture_name"] = getattr(texture, "name", "")
    ref = getattr(field, "source_object", None)
    if ref is not None:
        payload["source_object"] = persistent_source_key(ref)
        payload["source_matrix"] = _matrix_record(ref.matrix_world)
    if kind == "GUIDE":
        payload["guide_points"] = _guide_control_points(obj, matrix, _normalized_axis(matrix))
    return {
        "identity": persistent_source_key(obj) + ":native-field",
        "name_full": obj.name_full, "library": "", "role": "NATIVE_FIELD",
        "properties": {}, "matrix_world": _matrix_record(obj.matrix_world),
        "geometry": {"kind": "NATIVE_FIELD", "point_count": 0, "payload": payload},
    }


def _source_records(scene, depsgraph=None) -> tuple[dict, ...]:
    from .scene_inputs import persistent_source_key

    height = _height_source_record(scene)
    records = [] if height is None else [height]
    for obj in scene.objects:
        native = _native_force_record(obj)
        if native is not None:
            records.append(native)
        group = getattr(obj, "fluidsim", None)
        role = str(getattr(group, "role", "NONE")) if group is not None else "NONE"
        if role == "NONE" and not (
                getattr(group, "enabled", False)
                and getattr(group, "auto_inject_seed", False)):
            continue
        # Authored configuration remains identifiable while inactive, but no
        # geometry or external file is consumed until production admits it.
        enabled = bool(getattr(group, "enabled", False))
        visible = not getattr(obj, "hide_viewport", False)
        active = enabled and visible
        seed_active = enabled and bool(getattr(group, "auto_inject_seed", False))
        records.append({
            "identity": persistent_source_key(obj),
            "name_full": obj.name_full,
            # File name only: the folder a linked library sits in is machine
            # specific, and name_full above already carries the library name.
            "library": _library_name(obj),
            "role": role,
            "properties": _rna_record(
                group, ignored=_SOURCE_SIGNATURE_IGNORED_RNA),
            "matrix_world": _matrix_record(_authored(obj)) if active else (),
            "geometry": (_geometry_record(obj, depsgraph) if active else
                         {"kind": "INACTIVE", "point_count": 0}),
            "dependencies": (_dependencies(obj, group, depsgraph, seed_only=not active)
                             if active or seed_active else ()),
        })
    return tuple(records)


def source_signature(scene, depsgraph=None) -> str:
    """Return a persistent source/input signature for a Blender scene."""
    from ..io.cache import source_signature_from_records

    return source_signature_from_records(_source_records(scene, depsgraph))


def source_frame_stamp(scene, depsgraph, frame) -> str:
    """Return the stamp of every source and collider as evaluated at ``frame``.

    The source signature is taken once, at bake start, so a collider that only
    moves on frame 40 leaves it unchanged. The stamp is taken per frame and
    covers what animation can change (world matrix and evaluated geometry).

    The caller sets the frame and passes the depsgraph evaluated at it: this
    function reads the scene as it is and raises rather than hash another
    frame's state under ``frame``'s name.
    """
    from ..io.cache import source_frame_stamp_from_records

    frame = int(frame)
    current = int(scene.frame_current)
    if current != frame:
        raise ValueError(
            f"source_frame_stamp({frame}) needs the scene at frame {frame}, "
            f"but it is at frame {current}; call scene.frame_set first")
    return source_frame_stamp_from_records(_source_records(scene, depsgraph))


def settings_signature(scene) -> str:
    """Return the cache settings signature alone.

    Unlike the source signature it does not depend on the current frame:
    source records hash transforms and evaluated geometry, which an animated
    collider or emitter changes every frame.
    """
    from ..io.cache import settings_record

    return settings_record(_settings_record(scene))["signature"]


def legacy_settings_signatures(scene) -> tuple[str, ...]:
    """Signatures a cache baked before owner decision D1 may carry for the
    scene's current settings (that form hashed the compute device in)."""
    from ..io.cache import legacy_settings_signatures as _legacy

    return _legacy(_settings_record(scene))


def legacy_signature_bundles(scene, bundle: dict[str, str]) -> tuple[dict[str, str], ...]:
    """Pre-D1 identity bundles a cache baked from this scene may carry."""
    from ..io.cache import legacy_signature_bundles as _legacy

    return _legacy(bundle, _settings_record(scene))


def signature_bundle(scene, depsgraph=None) -> dict[str, str]:
    """Return the cache settings/source identity bundle for a scene."""
    from ..io.cache import signature_bundle_from_records

    return signature_bundle_from_records(
        _settings_record(scene), _source_records(scene, depsgraph))
