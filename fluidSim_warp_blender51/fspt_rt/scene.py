"""Read a Blender scene into the water tracer's inputs (static meshes, materials,
lamps, world, water material and camera).

Only this module touches bpy; it is imported lazily so the tracer and its
tests run without Blender. Spec v2 M1 support: Principled base colour,
roughness, metallic, transmission and emission; sun, point, spot (as point)
and area lamps; a world colour or an equirect environment image.
"""

from __future__ import annotations

import math

import numpy as np

from ..blender.scene_access import active_domain_object
from .lights import LIGHT_DISK, LIGHT_POINT, LIGHT_RECT, LIGHT_SUN, EnvSpec, LightSpec
from .tracer import CameraSpec, MaterialSpec, StaticMeshSpec, WaterSpec


def _principled(mat) -> MaterialSpec:
    spec = MaterialSpec()
    if mat is None:
        return spec
    spec.base = tuple(mat.diffuse_color[:3])
    spec.roughness = float(getattr(mat, "roughness", 0.5))
    spec.metallic = float(getattr(mat, "metallic", 0.0))
    if not mat.use_nodes or mat.node_tree is None:
        return spec
    node = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if node is None:
        return spec

    def val(name, default):
        sock = node.inputs.get(name)
        if sock is None:
            return default
        v = sock.default_value
        try:
            return tuple(v)
        except TypeError:
            return float(v)

    base = val("Base Color", (0.8, 0.8, 0.8, 1.0))
    spec.base = tuple(float(x) for x in base[:3])
    spec.roughness = float(val("Roughness", 0.5))
    spec.metallic = float(val("Metallic", 0.0))
    spec.transmission = float(val("Transmission Weight", val("Transmission", 0.0)))
    spec.ior = float(val("IOR", 1.45))
    em = val("Emission Color", (0.0, 0.0, 0.0, 1.0))
    strength = float(val("Emission Strength", 0.0))
    spec.emission = tuple(float(x) * strength for x in em[:3])
    return spec


def is_fluid_object(obj) -> bool:
    from ..blender.output_publication import is_output_object

    return is_output_object(obj)


def _skip_object(obj, domain) -> bool:
    if obj.type != "MESH" or obj.hide_render or obj == domain:
        return True
    return is_fluid_object(obj)


def collect_static(depsgraph) -> StaticMeshSpec:
    """Every visible static mesh, in world space, merged into one triangle set."""
    points, tris, tri_mat, cnormals = [], [], [], []
    materials: list[MaterialSpec] = []
    mat_index: dict[str, int] = {}
    offset = 0
    domain = active_domain_object(depsgraph.scene)
    for inst in depsgraph.object_instances:
        obj = inst.object
        if _skip_object(obj.original if hasattr(obj, "original") else obj, domain):
            continue
        mesh = obj.to_mesh()
        try:
            mesh.calc_loop_triangles()
            nt = len(mesh.loop_triangles)
            nv = len(mesh.vertices)
            if nt == 0 or nv == 0:
                continue
            m = np.array(inst.matrix_world, dtype=np.float64)
            co = np.empty(nv * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3).astype(np.float64)
            co = co @ m[:3, :3].T + m[:3, 3]
            vi = np.empty(nt * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("vertices", vi)
            li = np.empty(nt * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("loops", li)
            mi = np.empty(nt, dtype=np.int32)
            mesh.loop_triangles.foreach_get("material_index", mi)
            cn = np.empty(len(mesh.loops) * 3, dtype=np.float32)
            mesh.corner_normals.foreach_get("vector", cn)
            cn = cn.reshape(-1, 3)[li].astype(np.float64)
            try:
                nmat = np.linalg.inv(m[:3, :3]).T
            except np.linalg.LinAlgError:
                continue
            cn = cn @ nmat.T
            cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-12)
            # local material slots -> global table
            slots = []
            for slot in obj.material_slots or [None]:
                mat = slot.material if slot is not None else None
                key = mat.name if mat is not None else "<none>"
                if key not in mat_index:
                    mat_index[key] = len(materials)
                    materials.append(_principled(mat))
                slots.append(mat_index[key])
            slots_np = np.asarray(slots, dtype=np.int32)
            points.append(co.astype(np.float32))
            tris.append(vi.reshape(-1, 3) + offset)
            tri_mat.append(slots_np[np.clip(mi, 0, len(slots_np) - 1)])
            cnormals.append(cn.astype(np.float32))
            offset += nv
        finally:
            obj.to_mesh_clear()
    if not points:
        return StaticMeshSpec(np.zeros((0, 3), np.float32), np.zeros((0, 3), np.int32),
                              np.zeros(0, np.int32), np.zeros((0, 3), np.float32), [MaterialSpec()])
    return StaticMeshSpec(np.concatenate(points), np.concatenate(tris).astype(np.int32),
                          np.concatenate(tri_mat).astype(np.int32), np.concatenate(cnormals),
                          materials)


def collect_lamps(depsgraph) -> list[LightSpec]:
    out = []
    for inst in depsgraph.object_instances:
        obj = inst.object
        if obj.type != "LIGHT" or obj.original.hide_render:
            continue
        lamp = obj.data
        m = np.array(inst.matrix_world, dtype=np.float64)
        pos = tuple(m[:3, 3])
        z = m[:3, 2] / max(np.linalg.norm(m[:3, 2]), 1e-12)
        col = tuple(lamp.color[:3])
        if lamp.type == "SUN":
            out.append(LightSpec(LIGHT_SUN, normal=tuple(z), colour=col, strength=float(lamp.energy),
                                 angle=float(lamp.angle)))
        elif lamp.type in {"POINT", "SPOT"}:
            out.append(LightSpec(LIGHT_POINT, pos=pos, colour=col, strength=float(lamp.energy)))
        elif lamp.type == "AREA":
            sx = float(lamp.size)
            sy = float(lamp.size_y) if lamp.shape in {"RECTANGLE", "ELLIPSE"} else sx
            ux = m[:3, 0] * 0.5 * sx
            uy = m[:3, 1] * 0.5 * sy
            kind = LIGHT_RECT if lamp.shape in {"SQUARE", "RECTANGLE"} else LIGHT_DISK
            out.append(LightSpec(kind, pos=pos, normal=tuple(-z), axis_u=tuple(ux), axis_v=tuple(uy),
                                 colour=col, strength=float(lamp.energy)))
    return out


def _image_pixels(image) -> np.ndarray | None:
    if image is None or image.size[0] == 0 or image.size[1] == 0:
        return None
    w, h = image.size
    px = np.empty(w * h * image.channels, dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(h, w, image.channels)
    if image.channels < 3:
        px = np.repeat(px[..., :1], 3, axis=2)
    return np.ascontiguousarray(px[..., :3])   # rows bottom-up, as Blender stores them


def collect_world(scene) -> EnvSpec:
    world = scene.world
    if world is None:
        return EnvSpec(colour=(0.0, 0.0, 0.0), strength=0.0)
    spec = EnvSpec(colour=tuple(world.color[:3]), strength=1.0)
    if not world.use_nodes or world.node_tree is None:
        return spec
    nodes = world.node_tree.nodes
    out = next((n for n in nodes if n.type == "OUTPUT_WORLD" and n.is_active_output), None)
    bg = None
    if out is not None and out.inputs["Surface"].is_linked:
        bg = out.inputs["Surface"].links[0].from_node
    if bg is None or bg.type != "BACKGROUND":
        bg = next((n for n in nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        return spec
    spec.strength = float(bg.inputs["Strength"].default_value)
    col = bg.inputs["Color"]
    if col.is_linked:
        src = col.links[0].from_node
        if src.type == "TEX_ENVIRONMENT" and src.image is not None:
            spec.image = _image_pixels(src.image)
            spec.rot_z = _env_rotation(src)
        else:
            spec.colour = (0.5, 0.5, 0.5)
    else:
        spec.colour = tuple(col.default_value[:3])
    return spec


def _env_rotation(tex_node) -> float:
    """Z rotation of a Mapping node feeding the environment texture, if any."""
    vec = tex_node.inputs.get("Vector")
    if vec is None or not vec.is_linked:
        return 0.0
    src = vec.links[0].from_node
    if src.type != "MAPPING":
        return 0.0
    rot = src.inputs.get("Rotation")
    return float(rot.default_value[2]) if rot is not None else 0.0


def collect_water(scene, surface_name: str | None = None) -> WaterSpec:
    """The liquid's look, from the material on the published surface object.

    The Principled base colour is used as the colour left after one scene unit
    of water (Beer-Lambert), IOR as given, roughness clamped to the spec's 0.1.
    """
    from ..blender.output_publication import SURFACE_NAME, output_object

    if surface_name is None:
        obj = output_object(scene, SURFACE_NAME, ensure=False)
    else:
        obj = scene.objects.get(surface_name)
    mat = obj.active_material if obj is not None else None
    if mat is None:
        return WaterSpec()
    p = _principled(mat)
    return WaterSpec(ior=max(p.ior, 1.0001), absorption_colour=p.base, absorption_distance=1.0,
                     roughness=min(p.roughness, 0.1))


def collect_camera(scene, cam_obj=None) -> CameraSpec:
    cam_obj = cam_obj or scene.camera
    m = np.array(cam_obj.matrix_world, dtype=np.float64)
    fwd = -m[:3, 2]
    up = m[:3, 1]
    data = cam_obj.data
    r = scene.render
    aspect_w = r.resolution_x * r.pixel_aspect_x
    aspect_h = r.resolution_y * r.pixel_aspect_y
    if data.type == "ORTHO":
        width = data.ortho_scale if aspect_w >= aspect_h else data.ortho_scale * aspect_w / aspect_h
        return CameraSpec(tuple(m[:3, 3]), tuple(fwd), tuple(up), ortho_width=float(width), projection_aspect=aspect_w / aspect_h)
    sensor = data.sensor_width
    fit = data.sensor_fit
    if fit == "VERTICAL" or (fit == "AUTO" and aspect_h > aspect_w):
        sensor = data.sensor_height if fit == "VERTICAL" else data.sensor_width
        fov_y = 2.0 * math.atan(0.5 * sensor / data.lens)
        fov_x = 2.0 * math.atan(math.tan(0.5 * fov_y) * aspect_w / aspect_h)
    else:
        fov_x = 2.0 * math.atan(0.5 * sensor / data.lens)
    return CameraSpec(tuple(m[:3, 3]), tuple(fwd), tuple(up), fov_x=float(fov_x), projection_aspect=aspect_w / aspect_h)
