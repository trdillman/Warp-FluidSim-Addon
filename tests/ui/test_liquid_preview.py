"""Liquid Preview: settings, handler lifecycle, payload handoff and pass math.

Pure Python: Blender's ``bpy`` and ``gpu`` are replaced by small recording
doubles, so these run in the regular regression lane. The pixel truth is
``test_liquid_preview_reference.py``, which needs a real Blender.
"""

from __future__ import annotations

import ast
import copy
import dataclasses
import importlib
import math
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from test_operator_panel_behavior import (
    _draw_stage,
    _install_bpy_stub,
    _reload_module,
    _stage_context,
)

ROOT = Path(__file__).resolve().parents[2]
PROPERTIES = ROOT / "fluidSim_warp_blender51" / "properties.py"
PREVIEW_SETTINGS = (
    "liquid_preview_enabled",
    "liquid_preview_scale",
    "liquid_preview_radius_multiplier",
    "liquid_preview_absorption",
    "liquid_preview_whitewater",
)
HANDLER = "fluidSim_warp_blender51.blender.liquid_preview.handler"


# --- settings -------------------------------------------------------------

def _scene_group_fields():
    tree = ast.parse(PROPERTIES.read_text(encoding="utf-8"))
    group = next(node for node in tree.body
                 if isinstance(node, ast.ClassDef)
                 and node.name == "FLUIDSIM_PG_scene")
    fields = {}
    for node in group.body:
        if (isinstance(node, ast.AnnAssign)
                and isinstance(node.annotation, ast.Call)):
            keywords = {kw.arg: kw.value for kw in node.annotation.keywords}
            fields[node.target.id] = (node.annotation.func.id, keywords)
    return fields


def _literal(node):
    return ast.literal_eval(node)


def test_preview_settings_live_on_the_scene_display_group():
    fields = _scene_group_fields()
    factories = {name: fields[name][0] for name in PREVIEW_SETTINGS}
    assert factories == {
        "liquid_preview_enabled": "BoolProperty",
        "liquid_preview_scale": "FloatProperty",
        "liquid_preview_radius_multiplier": "FloatProperty",
        "liquid_preview_absorption": "FloatVectorProperty",
        "liquid_preview_whitewater": "BoolProperty",
    }
    kw = {name: fields[name][1] for name in PREVIEW_SETTINGS}
    assert _literal(kw["liquid_preview_enabled"]["default"]) is True
    assert _literal(kw["liquid_preview_scale"]["default"]) == 0.5
    assert 0.0 < _literal(kw["liquid_preview_scale"]["min"])
    assert _literal(kw["liquid_preview_scale"]["max"]) == 1.0
    assert _literal(kw["liquid_preview_radius_multiplier"]["default"]) > 0.0
    assert _literal(kw["liquid_preview_absorption"]["subtype"]) == "COLOR"
    assert _literal(kw["liquid_preview_absorption"]["size"]) == 3
    assert _literal(kw["liquid_preview_whitewater"]["default"]) is True


def test_preview_settings_redraw_without_republishing_outputs():
    """An output refresh re-reads the solver; a display toggle must not."""
    fields = _scene_group_fields()
    updates = {name: fields[name][1]["update"].id for name in PREVIEW_SETTINGS}
    assert updates.pop("liquid_preview_enabled") == "_on_liquid_preview_changed"
    assert set(updates.values()) == {"_redraw_liquid_preview"}


def test_preview_settings_are_output_only_and_scene_owned(monkeypatch):
    _install_bpy_stub(monkeypatch)
    from fluidSim_warp_blender51.blender.pending_settings import (
        SETTING_TRANSITION_REGISTRY,
        SettingTier,
    )
    from fluidSim_warp_blender51.presets.schema import SCENE_OWNED_SETTINGS

    for name in PREVIEW_SETTINGS:
        assert SETTING_TRANSITION_REGISTRY[name] is SettingTier.OUTPUT, name
        assert name in SCENE_OWNED_SETTINGS, name


def test_enable_callback_syncs_the_handler_and_contains_failures(monkeypatch):
    _install_bpy_stub(monkeypatch)
    properties = _reload_module("fluidSim_warp_blender51.properties")
    handler = importlib.import_module(HANDLER)
    calls = []
    monkeypatch.setattr(handler, "sync_registration",
                        lambda *a, **k: calls.append("sync"))
    monkeypatch.setattr(handler, "tag_redraw", lambda: calls.append("redraw"))
    group = SimpleNamespace(status="")
    properties._on_liquid_preview_changed(group, SimpleNamespace(scene=None))
    assert calls == ["sync", "redraw"]

    def broken(*_args, **_kwargs):
        raise RuntimeError("no window manager")

    monkeypatch.setattr(handler, "sync_registration", broken)
    properties._on_liquid_preview_changed(group, SimpleNamespace(scene=None))
    assert "Liquid Preview" in group.status


# --- operator and Look stage -----------------------------------------------

def test_toggle_operator_flips_the_scene_setting(monkeypatch):
    _install_bpy_stub(monkeypatch)
    operators = _reload_module("fluidSim_warp_blender51.operators")
    op_cls = operators.FLUIDSIM_OT_toggle_liquid_preview
    assert op_cls.bl_idname == "fluidsim.toggle_liquid_preview"
    fs = SimpleNamespace(liquid_preview_enabled=False,
                         liquid_view_mode="PARTICLES")
    context = SimpleNamespace(scene=SimpleNamespace(fluidsim=fs))
    assert op_cls.poll(context)
    assert not op_cls.poll(SimpleNamespace(scene=None))
    op = op_cls()
    assert op.execute(context) == {"FINISHED"}
    assert fs.liquid_preview_enabled is True
    assert op.execute(context) == {"FINISHED"}
    assert fs.liquid_preview_enabled is False


def test_preview_draws_whitewater_only_while_it_is_shown():
    from types import SimpleNamespace

    from fluidSim_warp_blender51.blender.liquid_preview import passes

    def read(show, preview):
        fs = SimpleNamespace(
            liquid_preview_scale=0.5, liquid_preview_radius_multiplier=2.0,
            liquid_preview_absorption=(0.25, 0.6, 0.75),
            liquid_preview_whitewater=preview, show_whitewater=show)
        return passes.preview_settings(fs).whitewater

    assert read(True, True) is True
    assert read(False, True) is False  # the eye in Look hides it in Preview too
    assert read(True, False) is False  # the Properties-only setting still narrows it


def _preview_scene_overrides(**overrides):
    values = {
        "liquid_preview_enabled": False, "liquid_preview_scale": 0.5,
        "liquid_preview_radius_multiplier": 2.0,
        "liquid_preview_absorption": (0.25, 0.6, 0.75),
        "liquid_preview_whitewater": True}
    values.update(overrides)
    return values


def test_look_stage_mirrors_the_toggle_on_the_scene_group(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, scene_settings, _domain = _stage_context(
        scene_overrides=_preview_scene_overrides(liquid_display_mode="SURFACE"))
    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    drawn = {call["name"]: call["data"] for call in look.prop_calls}
    assert drawn["liquid_display_mode"] is scene_settings
    assert not {"liquid_preview_scale", "liquid_preview_absorption"} & set(drawn)

    context, scene_settings, _domain = _stage_context(
        scene_overrides=_preview_scene_overrides(liquid_preview_enabled=True, liquid_display_mode="PREVIEW"))
    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    drawn = {call["name"]: call["data"] for call in look.prop_calls}
    # Preview whitewater has no row of its own: the Whitewater eye covers it.
    for name in set(PREVIEW_SETTINGS) - {"liquid_preview_enabled", "liquid_preview_whitewater"}:
        assert drawn[name] is scene_settings, name
    assert "liquid_preview_whitewater" not in drawn


def test_look_stage_explains_a_preview_with_no_published_particles(monkeypatch):
    _install_bpy_stub(monkeypatch)
    ui_stages = _reload_module("fluidSim_warp_blender51.blender.ui_stages")
    context, _scene, _domain = _stage_context(
        scene_overrides=_preview_scene_overrides(
            liquid_preview_enabled=True, liquid_view_mode="SURFACE"))
    look = _draw_stage(ui_stages.FLUIDSIM_STAGE_PT_look, context)
    assert not any("pick a particle view" in label["text"].lower() for label in look.labels)


# --- handler lifecycle -----------------------------------------------------

class _KeymapItems(list):
    def new(self, idname, type, value, **kwargs):
        item = SimpleNamespace(idname=idname, type=type, value=value, **kwargs)
        self.append(item)
        return item


class _Keymaps(list):
    def new(self, name, space_type="EMPTY", **_kwargs):
        keymap = SimpleNamespace(name=name, space_type=space_type,
                                 keymap_items=_KeymapItems())
        self.append(keymap)
        return keymap


def _install_handler_bpy(monkeypatch, scenes=(), *, keyconfig=True):
    draw_handlers = []

    class SpaceView3D:
        @staticmethod
        def draw_handler_add(callback, args, region, event):
            handle = object()
            draw_handlers.append((handle, callback, region, event))
            return handle

        @staticmethod
        def draw_handler_remove(handle, region):
            for entry in list(draw_handlers):
                if entry[0] is handle and entry[2] == region:
                    draw_handlers.remove(entry)
                    return
            raise ValueError("unknown draw handle")

    keymaps = _Keymaps()
    fake_bpy = types.ModuleType("bpy")
    fake_bpy.types = SimpleNamespace(SpaceView3D=SpaceView3D)
    fake_bpy.app = SimpleNamespace(handlers=SimpleNamespace(
        load_post=[], load_pre=[], save_pre=[], persistent=lambda fn: fn))
    fake_bpy.data = SimpleNamespace(scenes=list(scenes))
    fake_bpy.context = SimpleNamespace(
        window_manager=SimpleNamespace(keyconfigs=SimpleNamespace(
            addon=SimpleNamespace(keymaps=keymaps) if keyconfig else None)),
        screen=SimpleNamespace(areas=[]),
    )
    monkeypatch.setitem(sys.modules, "bpy", fake_bpy)
    sys.modules.pop(HANDLER, None)
    handler = importlib.import_module(HANDLER)
    return handler, fake_bpy, draw_handlers, keymaps


def _scene(enabled):
    return SimpleNamespace(fluidsim=SimpleNamespace(
        **_preview_scene_overrides(liquid_preview_enabled=enabled)))


def test_mode_off_registers_no_draw_handler(monkeypatch):
    handler, _bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [_scene(False), SimpleNamespace(fluidsim=None)])
    handler.register()
    assert draw_handlers == []
    assert handler.is_draw_registered() is False
    handler.unregister()


def test_enable_disable_keeps_exactly_one_or_zero_handlers(monkeypatch):
    scene = _scene(False)
    handler, _bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [scene])
    handler.register()
    scene.fluidsim.liquid_preview_enabled = True
    handler.sync_registration()
    handler.sync_registration()
    assert len(draw_handlers) == 1
    _handle, _callback, region, event = draw_handlers[0]
    assert (region, event) == ("WINDOW", "POST_VIEW")
    scene.fluidsim.liquid_preview_enabled = False
    handler.sync_registration()
    assert draw_handlers == []
    handler.unregister()


def test_unregister_leaves_zero_handlers_keymaps_and_load_hooks(monkeypatch):
    handler, fake_bpy, draw_handlers, keymaps = _install_handler_bpy(
        monkeypatch, [_scene(True)])
    handler.register()
    assert len(draw_handlers) == 1
    items = [item for keymap in keymaps for item in keymap.keymap_items]
    assert [(i.idname, i.type, i.value) for i in items] == [
        ("fluidsim.toggle_liquid_preview", "L", "PRESS")]
    assert keymaps[0].space_type == "VIEW_3D"
    assert len(fake_bpy.app.handlers.load_post) == 1
    assert fake_bpy.app.handlers.save_pre == [handler._on_preview_save_pre]
    assert fake_bpy.app.handlers.load_pre == [handler._on_preview_load_pre]

    handler.unregister()
    handler.unregister()  # Reload Scripts may call it twice
    assert draw_handlers == []
    assert [item for keymap in keymaps for item in keymap.keymap_items] == []
    assert fake_bpy.app.handlers.load_post == []
    assert fake_bpy.app.handlers.save_pre == []
    assert fake_bpy.app.handlers.load_pre == []
    assert handler.is_draw_registered() is False


def test_register_without_an_addon_keyconfig_is_background_safe(monkeypatch):
    handler, _bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [_scene(False)], keyconfig=False)
    handler.register()
    handler.unregister()
    assert draw_handlers == []


def test_file_load_resyncs_registration(monkeypatch):
    handler, fake_bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [_scene(False)])
    handler.register()
    fake_bpy.data.scenes = [_scene(True)]
    for callback in fake_bpy.app.handlers.load_post:
        callback(None)
    assert len(draw_handlers) == 1
    handler.unregister()


def test_draw_failure_is_logged_once_and_never_raises(monkeypatch, capsys):
    handler, _fake_bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [_scene(True)])
    handler.register()
    calls = []

    def exploding_frame(_context):
        calls.append(1)
        raise RuntimeError("shader compile failed: backend said no")

    monkeypatch.setattr(handler, "_draw_frame", exploding_frame)
    _handle, callback, _region, _event = draw_handlers[0]
    assert callback() is None
    assert callback() is None
    assert calls == [1], "a failed session draws nothing afterwards"
    assert "backend said no" in handler.failure()
    assert capsys.readouterr().out.count("Liquid Preview") == 1
    handler.unregister()
    assert handler.failure() is None


def test_shader_compile_failure_sets_the_session_flag(monkeypatch, capsys):
    handler, fake_bpy, draw_handlers, _keymaps = _install_handler_bpy(
        monkeypatch, [_scene(True)])
    _install_gpu_double(monkeypatch, fail_compile=True)
    from fluidSim_warp_blender51.blender import output_publication

    _publish(output_publication, _payload(particles=np.ones((4, 3), np.float32)))
    fake_bpy.context.scene = fake_bpy.data.scenes[0]
    fake_bpy.context.region = SimpleNamespace(width=64, height=32)
    fake_bpy.context.region_data = _region_data()
    handler.register()
    _handle, callback, _region, _event = draw_handlers[0]
    callback()
    callback()
    assert "compile" in handler.failure()
    assert capsys.readouterr().out.count("Liquid Preview") == 1
    handler.unregister()


# --- payload handoff -------------------------------------------------------

def _payload(*, particles=None, whitewater=None, types_=None,
             particles_visible=True, whitewater_visible=True):
    from fluidSim_warp_blender51.blender import output_publication

    particles = (np.zeros((0, 3), np.float32) if particles is None
                 else particles)
    whitewater = (np.zeros((0, 3), np.float32) if whitewater is None
                  else whitewater)
    attributes = {} if types_ is None else {"type": types_}
    return output_publication.PublicationPayload(
        voxel_size=.1, publish_surface=False, surface_visible=False,
        surface_attribute_mode="NONE",
        surface_verts=np.zeros((0, 3), np.float32),
        surface_tris=np.zeros((0, 3), np.int32), surface_attributes={},
        particles_visible=particles_visible, particle_attribute_mode="NONE",
        particle_radius=.025, particles=particles, particle_attributes={},
        whitewater_visible=whitewater_visible,
        whitewater_output_mode="COMBINED", whitewater_attribute_mode="NONE",
        whitewater_radius=.015, whitewater=whitewater,
        whitewater_attributes=attributes)


def _publish(output_publication, payload, scene=None, monkeypatch=None, mutations=None):
    """Run publish_payload with every Blender ID mutation stubbed out."""
    patched = {
        "_require_bpy": lambda: None,
        "output_object": lambda *_a: None,
        "_clear_points": lambda *_a: None,
        "_ensure_point_object": lambda *_a: SimpleNamespace(),
        "_supports_pointcloud": lambda: True,
        "_swap_points": lambda *_a, **_k: None,
        "_ensure_material": lambda *_a: None,
        "_publish_whitewater_points": lambda *_a, **_k: None,
        "_hide_and_clear_output": lambda *_a: None,
        "_sync_render_inputs": lambda _scene: None,
    }
    if mutations is not None:
        patched.update({
            "_ensure_object": lambda _scene, name, *_a: mutations.append(name) or SimpleNamespace(),
            "_ensure_point_object": lambda _scene, name, *_a: mutations.append(name) or SimpleNamespace(),
            "_swap_mesh": lambda *_a, **_k: None,
        })
    saved = {name: getattr(output_publication, name) for name in patched}
    sys.modules.setdefault(
        "fluidSim_warp_blender51.blender.materials",
        SimpleNamespace(**{name: None for name in (
            "ensure_surface_material", "ensure_particle_material",
            "ensure_whitewater_material", "ensure_foam_material",
            "ensure_bubble_material", "ensure_spray_material")}))
    try:
        for name, value in patched.items():
            setattr(output_publication, name, value)
        output_publication.publish_payload(
            scene if scene is not None else SimpleNamespace(frame_current=7),
            payload)
    finally:
        for name, value in saved.items():
            setattr(output_publication, name, value)
    return output_publication.latest_published_points()


def test_publication_hands_over_an_immutable_read_only_record():
    from fluidSim_warp_blender51.blender import output_publication

    particles = np.arange(12, dtype=np.float32).reshape(4, 3)
    whitewater = np.ones((2, 3), np.float32)
    types_ = np.array([0, 2], np.int32)
    record = _publish(output_publication, _payload(
        particles=particles, whitewater=whitewater, types_=types_))

    assert record.particle_count == 4
    assert record.whitewater_count == 2
    assert record.scene_frame == 7
    assert record.particle_radius == pytest.approx(.025)
    assert np.shares_memory(record.positions, particles), "no copy"
    for array in (record.positions, record.whitewater,
                  record.whitewater_types):
        assert not array.flags.writeable
        with pytest.raises(ValueError):
            array[0] = 0
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.frame_id = 0
    assert particles.flags.writeable, "the publisher's array is untouched"

    again = _publish(output_publication, _payload(particles=particles))
    assert again.frame_id > record.frame_id
    assert again.whitewater_types is None


def test_hidden_outputs_hand_over_empty_points():
    from fluidSim_warp_blender51.blender import output_publication

    record = _publish(output_publication, _payload(
        particles=np.ones((3, 3), np.float32), particles_visible=False,
        whitewater=np.ones((3, 3), np.float32), whitewater_visible=False))
    assert record.particle_count == 0
    assert record.whitewater_count == 0
    output_publication.clear_published_points()
    assert output_publication.latest_published_points() is None


# --- GPU double: upload policy and readback pin ----------------------------

def _install_gpu_double(monkeypatch, *, fail_compile=False):
    log = SimpleNamespace(vertbufs=[], batches=[], textures=[], draws=[], vertex_inputs=[])
    # Models Blender 5.2: creating a GPUOffScreen leaves no framebuffer bound,
    # and bind() contexts restore whatever was active when they were entered.
    destination = None

    class GPUVertFormat:
        def __init__(self):
            self.attributes = {}

        def attr_add(self, id, **kwargs):
            self.attributes[id] = kwargs

    class GPUVertBuf:
        def __init__(self, fmt, length):
            self.attributes = fmt.attributes
            self.length = length
            self.filled = {}
            log.vertbufs.append(self)

        def attr_fill(self, name, data):
            data = np.asarray(data)
            assert len(data) == self.length
            self.filled[name] = data.copy()

    class GPUBatch:
        def __init__(self, type, buf):
            self.type = type
            self.buf = buf
            log.batches.append(self)

        def draw(self, shader):
            log.draws.append(("draw", self.type, log.active))

        def draw_range(self, shader, elem_start=0, elem_count=0):
            log.draws.append(("range", self.type, elem_count))
            log.targets.append((self.type, log.active))

    class _Shader:
        def __getattr__(self, name):
            return lambda *a, **k: None

    def create_from_info(_info):
        if fail_compile:
            raise RuntimeError("shader compile failed on this backend")
        return _Shader()

    class _Info:
        def vertex_in(self, index, kind, name):
            log.vertex_inputs.append((kind, name))

        def __getattr__(self, name):
            return lambda *a, **k: None

    class GPUTexture:
        def __init__(self, size, format="RGBA8", data=None, **_kwargs):
            log.textures.append((tuple(size), format))

        def filter_mode(self, _value):
            return None

    class _Bound:
        def __init__(self, target):
            self.target = target

        def __enter__(self):
            self.previous = log.active
            log.active = self.target
            return self

        def __exit__(self, *_exc):
            log.active = self.previous
            return False

    class _Framebuffer:
        def clear(self, **_kwargs):
            return None

        def bind(self):
            return _Bound(self)

    class GPUOffScreen:
        def __init__(self, width, height, format="RGBA8"):
            self.width, self.height = width, height
            self.texture_color = GPUTexture((width, height), format)
            log.active = None

        def bind(self):
            return _Bound(self)

        def clear(self, **_kwargs):  # stands in for its bound framebuffer
            return None

        def free(self):
            return None

    class GPUFrameBuffer(_Framebuffer):
        def __init__(self, depth_slot=None, color_slots=None):
            self.depth_slot, self.color_slots = depth_slot, color_slots

    class GPUUniformBuf:
        def __init__(self, data):
            log.ubo_updates = 1

        def update(self, data):
            log.ubo_updates += 1

    state = SimpleNamespace(
        blend_get=lambda: "NONE", blend_set=lambda _v: None,
        depth_test_get=lambda: "NONE", depth_test_set=lambda _v: None,
        depth_mask_get=lambda: False, depth_mask_set=lambda _v: None,
        program_point_size_set=lambda _v: None,
        viewport_get=lambda: (0, 0, 64, 32),
        viewport_set=lambda *_a: None,
        active_framebuffer_get=lambda: log.active,
    )
    fake_gpu = types.ModuleType("gpu")
    fake_gpu.types = SimpleNamespace(
        GPUVertFormat=GPUVertFormat, GPUVertBuf=GPUVertBuf, GPUBatch=GPUBatch,
        GPUTexture=GPUTexture, GPUOffScreen=GPUOffScreen,
        GPUFrameBuffer=GPUFrameBuffer,
        GPUShaderCreateInfo=_Info, GPUStageInterfaceInfo=lambda _n: _Info(),
        GPUUniformBuf=GPUUniformBuf,
        Buffer=lambda fmt, dims, data=None: data)
    fake_gpu.shader = SimpleNamespace(create_from_info=create_from_info)
    fake_gpu.state = state
    monkeypatch.setitem(sys.modules, "gpu", fake_gpu)
    destination = _Framebuffer()
    log.destination = destination
    log.active = destination
    log.targets = []
    return log


def _region_data():
    view = np.eye(4)
    proj = np.array([[1.5, 0, 0, 0], [0, 2.0, 0, 0],
                     [0, 0, -1.0002, -0.20002], [0, 0, -1.0, 0]])
    return SimpleNamespace(view_matrix=view, window_matrix=proj,
                           is_perspective=True)


def test_upload_happens_once_per_frame_id_not_per_redraw(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import passes

    log = _install_gpu_double(monkeypatch)
    renderer = passes.LiquidPreviewRenderer()
    first = _publish(output_publication, _payload(
        particles=np.ones((5000, 3), np.float32),
        whitewater=np.ones((10, 3), np.float32)))
    settings = passes.PreviewSettings()
    for _ in range(5):
        renderer.draw(first, view_matrix=np.eye(4),
                      projection_matrix=_region_data().window_matrix,
                      viewport=(0, 0, 640, 360), settings=settings)
    assert renderer.uploads == 1
    vbo = next(buf for buf in log.vertbufs
               if "pos" in buf.filled and "wtype" not in buf.filled)
    assert vbo.length == output_publication._point_capacity_for(5000)
    assert ("range", "POINTS", 5000) in log.draws

    second = _publish(output_publication, _payload(
        particles=np.ones((5100, 3), np.float32)))
    renderer.draw(second, view_matrix=np.eye(4),
                  projection_matrix=_region_data().window_matrix,
                  viewport=(0, 0, 640, 360), settings=settings)
    assert renderer.uploads == 2
    renderer.free()


def test_liquid_draws_land_in_the_framebuffer_bound_at_entry(monkeypatch):
    """Blender 5.2 unbinds the viewport when a GPUOffScreen is created, so
    the intermediate targets must not be offscreens or the composite is lost."""
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import passes

    log = _install_gpu_double(monkeypatch)
    renderer = passes.LiquidPreviewRenderer()
    record = _publish(output_publication, _payload(
        particles=np.ones((500, 3), np.float32),
        whitewater=np.ones((10, 3), np.float32)))
    renderer.draw(record, view_matrix=np.eye(4),
                  projection_matrix=_region_data().window_matrix,
                  viewport=(0, 0, 640, 360), settings=passes.PreviewSettings())
    composite = [d for d in log.draws if d[:2] == ("draw", "TRI_STRIP")][-1]
    assert composite[2] is log.destination
    assert log.targets[-1] == ("POINTS", log.destination)  # whitewater
    assert log.active is log.destination
    renderer.free()


class _CountingSolver:
    """A solver without ``particles``, so HostFrame takes the counted path."""

    frame = 3
    settings = SimpleNamespace(voxel_size=.1)

    def particle_positions(self):
        return np.ones((256, 3), np.float32)


def _live_scene(preview_enabled):
    fs = SimpleNamespace(
        show_surface=False, surface_attribute_mode="NONE",
        show_particles=True, particle_attribute_mode="NONE",
        particle_display_fraction=1.0, particle_display_scale=1.0,
        show_whitewater=False, whitewater_attribute_mode="NONE",
        whitewater_display_scale=1.0, whitewater_display_fraction=1.0,
        whitewater_output_mode="COMBINED",
        liquid_preview_enabled=preview_enabled)
    domain = SimpleNamespace(surface_enabled=False, whitewater_enabled=False)
    return SimpleNamespace(fluidsim=fs, frame_current=3), domain


def _one_published_frame(monkeypatch, output_publication, preview_enabled):
    from fluidSim_warp_blender51.blender.liquid_preview import passes
    from fluidSim_warp_blender51.sim.frame_output import (
        HostFrame,
        host_output_operation_counts,
    )

    scene, domain = _live_scene(preview_enabled)
    monkeypatch.setattr(output_publication, "_domain_settings",
                        lambda _scene: domain)
    monkeypatch.setattr(output_publication, "_particle_values",
                        lambda *_a, **_k: None)
    before = host_output_operation_counts()
    output_publication.output_cost_counts(reset=True)
    payload = output_publication.prepare_live_payload(
        scene, HostFrame(_CountingSolver()), publish_surface=False)
    record = _publish(output_publication, payload, scene=scene)
    if preview_enabled:
        renderer = passes.LiquidPreviewRenderer()
        for _ in range(3):
            renderer.draw(record, view_matrix=np.eye(4),
                          projection_matrix=_region_data().window_matrix,
                          viewport=(0, 0, 320, 180),
                          settings=passes.PreviewSettings())
        renderer.free()
    after = host_output_operation_counts()
    costs = output_publication.output_cost_counts()["live_adaptation"]
    return {
        "device_readbacks": after["device_readbacks"]
        - before["device_readbacks"],
        "host_frame_acquisitions": costs["host_frame_acquisitions"],
        "live_device_readbacks": costs["device_readbacks"],
    }


def test_liquid_preview_adds_no_device_readback(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    _install_gpu_double(monkeypatch)
    off = _one_published_frame(monkeypatch, output_publication, False)
    on = _one_published_frame(monkeypatch, output_publication, True)
    assert off["device_readbacks"] == 1, off
    assert on == off


# --- pure pass math --------------------------------------------------------

def test_filter_radius_matches_the_screen_space_formula():
    from fluidSim_warp_blender51.blender.liquid_preview.passes import (
        filter_radius_pixels,
    )

    tan_half = math.tan(math.radians(25.0))
    expected = math.ceil(540 * 0.05 / (2 * 2.0 * tan_half))
    assert filter_radius_pixels(0.05, 540, 2.0, tan_half) == expected
    assert filter_radius_pixels(0.05, 540, -2.0, tan_half) == expected, "|z|"
    near = filter_radius_pixels(0.05, 540, 0.5, tan_half, max_radius=10_000)
    far = filter_radius_pixels(0.05, 540, 8.0, tan_half)
    assert near > expected > far >= 1
    assert filter_radius_pixels(0.05, 540, 0.01, tan_half, max_radius=16) == 16
    assert filter_radius_pixels(0.05, 540, 0.0, tan_half) == 0
    assert filter_radius_pixels(0.0, 540, 2.0, tan_half) == 0


def test_offscreen_size_scales_and_never_collapses():
    from fluidSim_warp_blender51.blender.liquid_preview.passes import (
        offscreen_size,
    )

    assert offscreen_size(1920, 1080, 0.5) == (960, 540)
    assert offscreen_size(1920, 1080, 1.0) == (1920, 1080)
    assert offscreen_size(3, 1, 0.1) == (1, 1)
    assert offscreen_size(1920, 1080, 5.0) == (1920, 1080), "clamped to 1"


def test_absorption_follows_beer_lambert():
    from fluidSim_warp_blender51.blender.liquid_preview.passes import (
        absorption_coefficients,
    )

    coefficients = absorption_coefficients((1.0, 0.5, 0.0))
    assert coefficients[0] == pytest.approx(0.0)
    assert math.exp(-coefficients[1] * 1.0) == pytest.approx(0.5)
    assert math.isfinite(coefficients[2]) and coefficients[2] > 0


def test_blue_noise_tile_is_a_deterministic_rank_permutation():
    from fluidSim_warp_blender51.blender.liquid_preview.passes import (
        blue_noise_tile,
    )

    tile = blue_noise_tile()
    assert tile.shape == (64, 64)
    assert tile.dtype == np.float32
    ranks = np.sort((tile * 4096).round().astype(int).ravel())
    assert np.array_equal(ranks, np.arange(4096))
    assert np.array_equal(tile, blue_noise_tile())
    # Blue noise: little low-frequency energy compared with white noise.
    def low_frequency_share(values):
        spectrum = np.abs(np.fft.fft2(values - values.mean())) ** 2
        freq = np.hypot(*np.meshgrid(np.fft.fftfreq(64), np.fft.fftfreq(64)))
        return spectrum[(freq > 0) & (freq < 0.1)].sum() / spectrum.sum()

    white = np.random.default_rng(0).random((64, 64))
    assert low_frequency_share(tile) < 0.5 * low_frequency_share(white)


# --- reference helpers -----------------------------------------------------

def test_ssim_is_one_for_identical_images_and_drops_with_damage():
    from fluidSim_warp_blender51.blender.liquid_preview.reference import ssim

    rng = np.random.default_rng(1)
    image = (rng.random((60, 80, 4)) * 255).astype(np.uint8)
    assert ssim(image, image) == pytest.approx(1.0)
    noisy = np.clip(image + rng.normal(0, 40, image.shape), 0, 255)
    assert ssim(image, noisy.astype(np.uint8)) < 0.9
    with pytest.raises(ValueError):
        ssim(image, image[:-1])


def test_png_round_trip(tmp_path):
    from fluidSim_warp_blender51.blender.liquid_preview.reference import (
        read_png,
        write_png,
    )

    image = (np.random.default_rng(2).random((9, 7, 4)) * 255).astype(np.uint8)
    path = tmp_path / "round.png"
    write_png(path, image)
    assert np.array_equal(read_png(path), image)


def test_synthetic_payload_is_deterministic():
    from fluidSim_warp_blender51.blender.liquid_preview.reference import (
        synthetic_points,
    )

    first = synthetic_points(20_000, seed=4)
    second = synthetic_points(20_000, seed=4)
    for a, b in zip(first, second):
        assert np.array_equal(a, b)
    positions, whitewater, types_ = first
    assert positions.shape == (20_000, 3) and positions.dtype == np.float32
    assert set(np.unique(types_)) <= {0, 1, 2}
    assert len(whitewater) == len(types_)


def test_display_modes_change_only_liquid_viewport_objects(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, output_publication

    class Obj:
        def __init__(self):
            self.hidden = None
            self.hide_render = False
        def hide_set(self, value):
            self.hidden = value
        def hide_get(self):
            return self.hidden

    surface, particles, whitewater = Obj(), Obj(), Obj()
    objects = {output_publication.SURFACE_NAME: surface,
               output_publication.PARTICLES_NAME: particles,
               output_publication.WHITEWATER_NAME: whitewater}
    monkeypatch.setattr(output_publication, "output_object", lambda _s, name: objects.get(name))
    monkeypatch.setattr(output_publication, "_domain_settings",
                        lambda _scene: SimpleNamespace(surface_enabled=True))
    scene = SimpleNamespace(fluidsim=SimpleNamespace(
        liquid_display_mode="PREVIEW", show_surface=True, show_particles=True))
    for mode, expected in (("PREVIEW", True), ("SURFACE", False), ("OFF", True)):
        scene.fluidsim.liquid_display_mode = mode
        liquid_display.apply_viewport(scene)
        assert surface.hidden is expected
        # Render Outputs selects particles too, so the ordinary mode shows them.
        assert particles.hidden is expected
        assert whitewater.hidden is None
        assert not surface.hide_render and not particles.hide_render


def test_cached_hidden_particle_record_can_supply_preview():
    from fluidSim_warp_blender51.blender import output_publication
    scene = SimpleNamespace(frame_current=7, fluidsim=SimpleNamespace(liquid_preview_enabled=False))
    payload = _payload(particles=np.ones((3, 3), np.float32), particles_visible=False)
    output_publication._record_published_points(scene, payload, preserve_preview_points=True)
    assert output_publication.latest_published_points().particle_count == 3


def test_saved_mode_wins_and_legacy_preview_is_migrated(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display
    monkeypatch.setattr(liquid_display, "apply_viewport", lambda _scene: None)

    class Settings:
        def __init__(self, mode, preview, saved):
            self.liquid_display_mode = mode
            self.liquid_preview_enabled = preview
            self.saved = saved
        def is_property_set(self, name):
            return self.saved

    legacy = Settings("SURFACE", True, False)
    liquid_display.restore_scene(SimpleNamespace(fluidsim=legacy))
    assert legacy.liquid_display_mode == "PREVIEW"
    assert legacy.liquid_preview_enabled is True
    saved = Settings("OFF", True, True)
    liquid_display.restore_scene(SimpleNamespace(fluidsim=saved))
    assert saved.liquid_display_mode == "OFF"
    assert saved.liquid_preview_enabled is False


def test_restricted_registration_defers_scene_restore(monkeypatch):
    handler, fake_bpy, draw_handlers, _keymaps = _install_handler_bpy(monkeypatch)
    pending = []
    fake_bpy.app.timers = SimpleNamespace(
        is_registered=lambda fn: fn in pending,
        register=lambda fn, **_kw: pending.append(fn),
        unregister=lambda fn: pending.remove(fn))
    fake_bpy.data = SimpleNamespace()  # Blender registration restricts bpy.data
    handler.register()
    assert pending == [handler._restore_after_registration]
    fake_bpy.data = SimpleNamespace(scenes=[_scene(True)])
    pending.pop()()
    assert handler.is_draw_registered()
    handler.unregister()
    assert not draw_handlers


def test_display_applies_to_each_scene_view_layer(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    class Obj:
        name = "liquid"
        def __init__(self):
            self.calls = []
        def hide_set(self, value, *, view_layer):
            self.calls.append((value, view_layer))
        def hide_get(self, *, view_layer):
            return next((v for v, l in reversed(self.calls) if l is view_layer), None)
    surface, particles = Obj(), Obj()
    layers = [SimpleNamespace(objects={"liquid"}), SimpleNamespace(objects={"liquid"})]
    scene = SimpleNamespace(fluidsim=SimpleNamespace(liquid_display_mode="OFF"), view_layers=layers)
    monkeypatch.setattr(output_publication, "output_object", lambda _scene, name:
                        surface if name == output_publication.SURFACE_NAME else particles)
    liquid_display.apply_viewport(scene)
    assert surface.calls == [(True, layers[0]), (True, layers[1])]
    assert particles.calls == [(True, layers[0]), (True, layers[1])]


def test_display_writes_view_layer_visibility_only_when_it_changes(monkeypatch):
    """hide_set re-tags the depsgraph even for an equal value; publication runs
    per frame and inside Alembic export's frame updates, which crashed Blender
    5.2.0 (deg_check_base_in_depsgraph), so unchanged flags must not be rewritten."""
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    class Obj:
        name = "liquid"
        def __init__(self):
            self.calls = []
        def hide_set(self, value, *, view_layer):
            self.calls.append((value, view_layer))
        def hide_get(self, *, view_layer):
            return next((v for v, l in reversed(self.calls) if l is view_layer), None)
    surface, particles = Obj(), Obj()
    layers = [SimpleNamespace(objects={"liquid"}), SimpleNamespace(objects={"liquid"})]
    scene = SimpleNamespace(fluidsim=SimpleNamespace(liquid_display_mode="OFF"), view_layers=layers)
    monkeypatch.setattr(output_publication, "output_object", lambda _scene, name:
                        surface if name == output_publication.SURFACE_NAME else particles)
    monkeypatch.setattr(output_publication, "_domain_settings",
                        lambda _scene: SimpleNamespace(surface_enabled=True))
    liquid_display.apply_viewport(scene)
    assert len(surface.calls) == len(particles.calls) == 2
    for _ in range(3):
        liquid_display.apply_viewport(scene)
    assert len(surface.calls) == len(particles.calls) == 2
    scene.fluidsim.liquid_display_mode = "SURFACE"
    liquid_display.apply_viewport(scene)
    assert [c[0] for c in surface.calls[2:]] == [False, False]


def test_export_hold_keeps_display_policy_from_rehiding_outputs(monkeypatch):
    """Exporters un-hide the objects they sample; per-frame publication must not
    re-apply the display policy until they release (it crashed Blender 5.2.0)."""
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    class Obj:
        name = "liquid"
        def __init__(self):
            self.calls = []
        def hide_set(self, value, *, view_layer):
            self.calls.append((value, view_layer))
        def hide_get(self, *, view_layer):
            return next((v for v, l in reversed(self.calls) if l is view_layer), None)
    surface, particles = Obj(), Obj()
    layers = [SimpleNamespace(objects={"liquid"})]
    scene = SimpleNamespace(fluidsim=SimpleNamespace(liquid_display_mode="OFF"), view_layers=layers)
    monkeypatch.setattr(output_publication, "output_object", lambda _scene, name:
                        surface if name == output_publication.SURFACE_NAME else particles)
    liquid_display.hold_viewport()
    try:
        liquid_display.apply_viewport(scene)
        assert surface.calls == [] and particles.calls == []
    finally:
        liquid_display.release_viewport()
    liquid_display.release_viewport()  # an unbalanced release never goes negative
    liquid_display.apply_viewport(scene)
    assert len(surface.calls) == len(particles.calls) == 1


@pytest.mark.parametrize("hold_depth", [0, 1, 2])
def test_view_layer_write_is_deferred_out_of_the_frame_update(monkeypatch, hold_depth):
    """Changing a base's hide flag inside the frame-change handler crashed
    Blender 5.2.0 (deg_check_base_in_depsgraph), so a changed flag is written
    from a timer instead, and an unchanged one schedules nothing."""
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    monkeypatch.setattr(liquid_display, "_HELD", 0)
    monkeypatch.setattr(liquid_display, "_PENDING", set())
    class Obj:
        name = "liquid"
        def __init__(self):
            self.calls = []
        def hide_set(self, value, *, view_layer):
            self.calls.append((value, view_layer))
        def hide_get(self, *, view_layer):
            return next((v for v, l in reversed(self.calls) if l is view_layer), False)
    surface, particles = Obj(), Obj()
    layers = [SimpleNamespace(objects={"liquid"})]
    scene = SimpleNamespace(name="Scene", view_layers=layers,
                            fluidsim=SimpleNamespace(liquid_display_mode="OFF"))
    timers = []
    fake_bpy = SimpleNamespace(
        app=SimpleNamespace(timers=SimpleNamespace(
            is_registered=lambda fn: fn in timers,
            register=lambda fn, **_kw: timers.append(fn))),
        data=SimpleNamespace(scenes=[scene]))
    monkeypatch.setitem(sys.modules, "bpy", fake_bpy)
    monkeypatch.setattr(output_publication, "output_object", lambda _scene, name:
                        surface if name == output_publication.SURFACE_NAME else particles)
    for _ in range(hold_depth):
        liquid_display.hold_viewport()
    liquid_display.apply_viewport(scene)
    liquid_display.apply_viewport(scene)
    assert surface.calls == [] and particles.calls == []
    assert timers == ([] if hold_depth else [liquid_display._flush_pending])
    for _ in range(hold_depth):
        # A timer dispatched during an export must retain the request until
        # every nested exporter releases its visibility hold.
        assert liquid_display._flush_pending() is None
        assert liquid_display._PENDING == {scene.name}
        assert surface.calls == [] and particles.calls == []
        liquid_display.release_viewport()
    assert timers == [liquid_display._flush_pending]
    assert timers.pop()() is None
    assert surface.calls == [(True, layers[0])] and particles.calls == [(True, layers[0])]
    liquid_display.apply_viewport(scene)  # nothing changed: nothing scheduled
    assert timers == []


def test_outermost_export_release_reconciles_new_output_visibility(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    _handler, fake_bpy, _draw, _keys = _install_handler_bpy(monkeypatch)
    timers = []
    fake_bpy.app.timers = SimpleNamespace(
        is_registered=lambda fn: fn in timers,
        register=lambda fn, **_kw: timers.append(fn),
        unregister=lambda fn: timers.remove(fn))
    monkeypatch.setattr(liquid_display, '_PENDING', set())
    monkeypatch.setattr(liquid_display, '_HELD', 0)

    class Obj:
        name = 'new-particles'
        hidden = False

        def hide_get(self, **_kwargs):
            return self.hidden

        def hide_set(self, hidden, **_kwargs):
            self.hidden = hidden

    particles = Obj()
    scene = SimpleNamespace(name='Scene', view_layers=[],
                            fluidsim=SimpleNamespace(liquid_display_mode='OFF'))
    fake_bpy.data.scenes = [scene]
    monkeypatch.setattr(output_publication, 'output_object', lambda _scene, name:
                        particles if name == output_publication.PARTICLES_NAME else None)
    monkeypatch.setattr(output_publication, '_domain_settings',
                        lambda _scene: SimpleNamespace(surface_enabled=True))
    liquid_display.hold_viewport()
    liquid_display.hold_viewport()
    liquid_display.apply_viewport(scene)
    assert not particles.hidden
    liquid_display._flush_pending()  # a timer queued before export may fire
    assert not particles.hidden
    liquid_display.release_viewport()
    assert not timers and not particles.hidden
    liquid_display.release_viewport()
    assert len(timers) == 1
    assert not particles.hidden, 'reconciliation must stay outside frame updates'
    timers.pop()()
    assert particles.hidden


@pytest.mark.parametrize('boundary', ['unregister', 'load'])
def test_display_policy_state_is_cleared_at_lifecycle_boundary(monkeypatch, boundary):
    from fluidSim_warp_blender51.blender import liquid_display
    handler, fake_bpy, _draw, _keys = _install_handler_bpy(monkeypatch)
    timers = [liquid_display._flush_pending]
    fake_bpy.app.timers = SimpleNamespace(
        is_registered=lambda fn: fn in timers,
        register=lambda fn, **_kw: timers.append(fn),
        unregister=lambda fn: timers.remove(fn))
    monkeypatch.setattr(liquid_display, '_PENDING', {'old-scene'})
    monkeypatch.setattr(liquid_display, '_HELD', 1)
    if boundary == 'unregister':
        handler.unregister()
    else:
        handler._on_load_post()
    assert timers == []
    assert not liquid_display._PENDING
    assert liquid_display._HELD == 0


@pytest.mark.parametrize("preview", [True, False])
def test_load_publishes_saved_points_only_for_preview_scenes(monkeypatch, preview):
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    handler, fake_bpy, _draw, _keys = _install_handler_bpy(monkeypatch)
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(liquid_preview_enabled=preview))
    fake_bpy.data = SimpleNamespace(scenes=[scene])
    seeded = []
    monkeypatch.setattr(liquid_display, "restore_scene", lambda _scene: None)
    monkeypatch.setattr(
        output_publication, "seed_published_points_from_saved_outputs",
        lambda target: seeded.append(target))

    handler._on_load_post()

    assert seeded == ([scene] if preview else [])


def test_load_seeds_the_displayed_preview_scene_of_several(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, output_publication
    handler, fake_bpy, _draw, _keys = _install_handler_bpy(monkeypatch)
    first, active = (SimpleNamespace(fluidsim=SimpleNamespace(liquid_preview_enabled=True))
                     for _ in range(2))
    fake_bpy.data = SimpleNamespace(scenes=[first, active])
    fake_bpy.context = SimpleNamespace(scene=active)
    seeded = []
    monkeypatch.setattr(liquid_display, "restore_scene", lambda _scene: None)
    monkeypatch.setattr(
        output_publication, "seed_published_points_from_saved_outputs",
        lambda target: seeded.append(target))

    handler._on_load_post()

    assert seeded == [active]


def test_viewport_eyes_decide_the_3d_view_not_the_render_flags(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display
    scene, _domain = _live_scene(False)
    fs = scene.fluidsim
    fs.liquid_display_mode = "SURFACE"
    fs.show_surface, fs.show_particles = True, False       # render: surface only
    fs.view_surface, fs.view_particles = False, True       # eyes: particles only
    assert liquid_display.viewport_families(scene, True) == (False, True)
    fs.view_surface, fs.view_particles = True, True
    assert liquid_display.viewport_families(scene, True) == (True, True)
    # A surface that is not generated cannot be shown, whatever its eye says.
    assert liquid_display.viewport_families(scene, False) == (False, True)
    # Both eyes closed still never leaves Outputs blank; Off is the way to hide.
    fs.view_surface = fs.view_particles = False
    assert liquid_display.viewport_families(scene, True) == (True, False)


def test_scene_without_eyes_still_follows_its_render_flags():
    from fluidSim_warp_blender51.blender import liquid_display
    scene, _domain = _live_scene(False)
    scene.fluidsim.liquid_display_mode = "SURFACE"
    scene.fluidsim.show_surface, scene.fluidsim.show_particles = True, True
    assert liquid_display.viewport_families(scene, True) == (True, True)


def test_gpu_particles_remain_visible_when_surface_eye_opens(monkeypatch):
    from fluidSim_warp_blender51.blender import gpu_particle_owner, output_publication

    scene, _domain = _live_scene(False)
    scene.fluidsim.liquid_display_mode = "SURFACE"
    scene.fluidsim.view_surface = False
    scene.fluidsim.view_particles = True
    settings = SimpleNamespace(surface_enabled=True)
    monkeypatch.setattr(output_publication, "_domain_settings", lambda _scene: settings)
    surface = SimpleNamespace(data=SimpleNamespace(vertices=(1,)))
    monkeypatch.setattr(output_publication, "output_object", lambda *_args: surface)
    assert gpu_particle_owner._particles_visible(scene)
    scene.fluidsim.view_surface = True
    assert gpu_particle_owner._particles_visible(scene)
    scene.fluidsim.view_particles = False
    assert not gpu_particle_owner._particles_visible(scene)


def test_old_files_start_their_eyes_at_the_render_flags(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display
    scene, _domain = _live_scene(False)
    fs = scene.fluidsim
    fs.liquid_display_mode = "SURFACE"
    fs.show_surface, fs.show_particles = False, True
    fs.view_surface, fs.view_particles = True, False       # the property defaults
    fs.is_property_set = lambda name: name == "liquid_display_mode"
    monkeypatch.setattr(liquid_display, "apply_viewport", lambda _scene: None)
    liquid_display.restore_scene(scene)
    assert (fs.view_surface, fs.view_particles) == (False, True)
    # A file that already has eyes keeps them.
    fs.view_surface, fs.view_particles = True, True
    fs.is_property_set = lambda _name: True
    liquid_display.restore_scene(scene)
    assert (fs.view_surface, fs.view_particles) == (True, True)


def test_particle_only_legacy_scene_migrates_to_preview(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, scene_access
    scene, domain = _live_scene(False)
    scene.fluidsim.liquid_display_mode = "SURFACE"
    scene.fluidsim.is_property_set = lambda _name: False
    monkeypatch.setattr(scene_access, "active_domain_settings", lambda _scene: domain)
    monkeypatch.setattr(liquid_display, "apply_viewport", lambda _scene: None)
    liquid_display.restore_scene(scene)
    assert scene.fluidsim.liquid_display_mode == "PREVIEW"
    assert scene.fluidsim.liquid_preview_enabled


@pytest.mark.parametrize("cached", [False, True])
@pytest.mark.parametrize("surface_enabled", [False, True])
def test_viewport_geometry_is_independent_of_render_flags(monkeypatch, cached, surface_enabled):
    from fluidSim_warp_blender51.blender import output_publication as output
    scene, domain = _live_scene(False)
    scene.fluidsim.liquid_display_mode = "SURFACE"
    scene.fluidsim.show_particles = False
    domain.surface_enabled = surface_enabled
    monkeypatch.setattr(output, "_domain_settings", lambda _scene: domain)
    monkeypatch.setattr(output, "_particle_values", lambda *_a, **_k: None)
    verts = np.ones((3, 3), np.float32)
    tris = np.array([[0, 1, 2]], np.int32)

    class Host:
        solver = _CountingSolver()
        surface_mesh = (verts, tris)
        def positions_strided(self, _step):
            return np.ones((4, 3), np.float32)
        def output_attributes(self, *_a, **_k):
            return {}

    if cached:
        payload = output.prepare_cache_payload(scene, {
            "positions": np.ones((4, 3), np.float32),
            "surface_verts": verts, "surface_tris": tris})
    else:
        payload = output.prepare_live_payload(scene, Host())
    assert not payload.surface_visible and not payload.particles_visible
    assert payload.viewport_surface is surface_enabled
    assert payload.viewport_particles is not surface_enabled
    assert payload.retain_cache_geometry is cached
    if surface_enabled:
        assert len(payload.surface_verts) == 3
    else:
        assert len(payload.particles) == 4
    mutations = []
    _publish(output, payload, scene=scene, mutations=mutations)
    expected = [output.SURFACE_NAME] if surface_enabled or cached else []
    if cached or not surface_enabled:
        expected.append(output.PARTICLES_NAME)
    assert mutations == expected


@pytest.mark.parametrize("mode,failed", [("SURFACE", False), ("PREVIEW", True)])
def test_no_mesh_fallback_unhides_particles_without_enabling_render(monkeypatch, mode, failed):
    from fluidSim_warp_blender51.blender import liquid_display
    from fluidSim_warp_blender51.blender import output_publication as output
    from fluidSim_warp_blender51.blender.liquid_preview import handler
    scene, domain = _live_scene(mode == "PREVIEW")
    scene.fluidsim.liquid_display_mode = mode
    scene.fluidsim.show_particles = False
    monkeypatch.setattr(output, "_domain_settings", lambda _scene: domain)
    monkeypatch.setattr(handler, "failure", lambda: "shader failed" if failed else None)

    class Obj:
        hide_viewport = True
        hide_render = True
        def hide_set(self, hidden):
            self.hidden = hidden
        def hide_get(self):
            return getattr(self, "hidden", None)

    surface, particles = Obj(), Obj()
    monkeypatch.setattr(output, "output_object", lambda _scene, name:
                        surface if name == output.SURFACE_NAME else particles)
    liquid_display.apply_viewport(scene)
    assert surface.hidden
    assert not particles.hidden and not particles.hide_viewport
    assert particles.hide_render


@pytest.mark.parametrize("initial_mode", ["PREVIEW", "OFF"])
@pytest.mark.parametrize("has_mesh", [False, True])
def test_paused_cache_keeps_both_representations_for_mode_changes(monkeypatch, initial_mode, has_mesh):
    from fluidSim_warp_blender51.blender import liquid_display
    from fluidSim_warp_blender51.blender import output_publication as output
    scene, domain = _live_scene(initial_mode == "PREVIEW")
    scene.fluidsim.liquid_display_mode = initial_mode
    scene.fluidsim.show_particles = False
    domain.surface_enabled = True
    monkeypatch.setattr(output, "_domain_settings", lambda _scene: domain)
    verts = np.ones((3 if has_mesh else 0, 3), np.float32)
    payload = output.prepare_cache_payload(scene, {
        "positions": np.ones((4, 3), np.float32), "surface_verts": verts,
        "surface_tris": np.array([[0, 1, 2]], np.int32) if has_mesh else np.zeros((0, 3), np.int32)})
    assert not payload.surface_visible and not payload.particles_visible
    mutations = []
    _publish(output, payload, scene=scene, mutations=mutations)
    assert mutations == [output.SURFACE_NAME, output.PARTICLES_NAME]

    class Obj:
        hide_viewport = True
        hide_render = True
        def hide_set(self, hidden):
            self.hidden = hidden
        def hide_get(self):
            return getattr(self, "hidden", None)
    surface, particles = Obj(), Obj()
    surface.data = SimpleNamespace(vertices=payload.surface_verts)
    monkeypatch.setattr(output, "output_object", lambda _scene, name:
                        surface if name == output.SURFACE_NAME else particles)
    scene.fluidsim.liquid_display_mode = "SURFACE"
    liquid_display.apply_viewport(scene)  # metadata only, no solver/cache read
    assert surface.hidden is not has_mesh
    assert particles.hidden is has_mesh
    assert surface.hide_render and particles.hide_render


def test_renderer_fallback_refresh_is_deferred_deduplicated_and_removed(monkeypatch):
    from fluidSim_warp_blender51.blender import liquid_display, pending_settings
    handler, fake_bpy, _draw_handlers, _keymaps = _install_handler_bpy(monkeypatch)
    pending, refreshed = [], []
    fake_bpy.app.timers = SimpleNamespace(
        is_registered=lambda fn: fn in pending,
        register=lambda fn, **_kw: pending.append(fn),
        unregister=lambda fn: pending.remove(fn))
    scene = _scene(True)
    fake_bpy.data.scenes = [scene, _scene(False)]
    monkeypatch.setattr(liquid_display, "apply_viewport", lambda _scene: None)
    monkeypatch.setattr(pending_settings, "request_scene_update",
                        lambda scene, action: refreshed.append((scene, action)))
    liquid_display.show_surface_fallback(scene)
    liquid_display.show_surface_fallback(scene)
    assert pending == [liquid_display._refresh_fallback_outputs]
    assert not refreshed
    pending.pop()()
    assert refreshed == [(scene, pending_settings.SceneUpdate.OUTPUT)]
    liquid_display.show_surface_fallback(scene)
    handler.unregister()
    assert not pending


def test_apply_viewport_does_not_rewrite_unchanged_hide_state(monkeypatch):
    """Per-frame republishing (e.g. during Alembic export) must not re-tag the view layer."""
    from fluidSim_warp_blender51.blender import liquid_display, output_publication

    class Obj:
        name = "liquid"
        def __init__(self, hidden):
            self.hidden = hidden
            self.sets = 0
        def hide_get(self, *, view_layer=None):
            return self.hidden
        def hide_set(self, value, *, view_layer=None):
            self.sets += 1
            self.hidden = value

    surface, particles = Obj(hidden=True), Obj(hidden=True)
    surface.data = SimpleNamespace(vertices=[(0.0, 0.0, 0.0)])
    monkeypatch.setattr(output_publication, "_domain_settings",
                        lambda _scene: SimpleNamespace(surface_enabled=True))
    layer = SimpleNamespace(objects={"liquid"})
    scene = SimpleNamespace(fluidsim=SimpleNamespace(liquid_display_mode="OFF"), view_layers=[layer])
    monkeypatch.setattr(output_publication, "output_object", lambda _scene, name:
                        surface if name == output_publication.SURFACE_NAME else particles)
    for _ in range(3):
        liquid_display.apply_viewport(scene)
    assert surface.sets == 0 and particles.sets == 0
    scene.fluidsim.liquid_display_mode = "SURFACE"
    liquid_display.apply_viewport(scene)
    assert surface.hidden is False and surface.sets == 1
    liquid_display.apply_viewport(scene)
    assert surface.sets == 1


@pytest.mark.parametrize("render_particles", [False, True])
def test_live_preview_survives_save_reopen_with_selected_render_outputs(monkeypatch, render_particles):
    """Produce real publication buffers, save IDs, lose RAM, then run the load consumer."""
    from fluidSim_warp_blender51 import blender as blender_package
    from fluidSim_warp_blender51.blender import output_publication as output

    class Attribute:
        domain = "POINT"

        def __init__(self, name, components):
            self.name = name
            self.data_type = "FLOAT_VECTOR" if components == 3 else "FLOAT"
            self.data = self
            self.values = np.zeros((output._point_capacity_for(4), components), np.float32)

        def __len__(self):
            return len(self.values)

        def foreach_set(self, _prop, values):
            self.values[:] = np.asarray(values).reshape(self.values.shape)

        def foreach_get(self, _prop, values):
            values[:] = self.values.ravel()

    class Attributes(dict):
        def __iter__(self):
            return iter(self.values())

    class Cloud:
        users = 1

        def __init__(self):
            self.points = [None] * output._point_capacity_for(4)
            self.attributes = Attributes({name: Attribute(name, size)
                                          for name, size in (("position", 3), ("radius", 1))})

        def resize(self, _count):
            raise AssertionError("the bounded cloud must reuse its buffer")

        def update_tag(self):
            pass

    class Obj(dict):
        def __init__(self, name):
            super().__init__()
            self.name = name
            self.type = "POINTCLOUD" if name == output.PARTICLES_NAME else "MESH"
            self.data = Cloud() if self.type == "POINTCLOUD" else SimpleNamespace(vertices=[])
            self.hide_viewport = self.hide_render = self.hidden = False

        def hide_get(self):
            return self.hidden

        def hide_set(self, value):
            self.hidden = value

    scene, domain = _live_scene(True)
    fs = scene.fluidsim
    fs.liquid_display_mode = "PREVIEW"
    fs.is_property_set = lambda _name: True
    fs.show_surface, fs.show_particles = not render_particles, render_particles
    fs.domain_object = SimpleNamespace(fluidsim_domain=domain)
    fs.output_collection_name = "Owned Preview"
    scene.as_pointer = lambda: 101
    domain.surface_enabled = True
    handler, fake_bpy, _draw, _keys = _install_handler_bpy(monkeypatch, [scene])
    fake_bpy.context.scene = scene
    objects, readbacks = {}, []

    def resolve(target, name, *, ensure=True):
        return objects.get((target.fluidsim.output_collection_name, name))

    def ensure(target, name, *_args):
        return objects.setdefault((target.fluidsim.output_collection_name, name), Obj(name))

    monkeypatch.setattr(output, "_require_bpy", lambda: None)
    monkeypatch.setattr(output, "output_object", resolve)
    monkeypatch.setattr(output, "_ensure_object", ensure)
    monkeypatch.setattr(output, "_ensure_point_object", ensure)
    monkeypatch.setattr(output, "_supports_pointcloud", lambda: True)
    monkeypatch.setattr(output, "_swap_mesh", lambda obj, verts, *_a: setattr(obj.data, "vertices", verts))
    monkeypatch.setattr(output, "_ensure_material", lambda *_a: None)
    monkeypatch.setattr(output, "_sync_render_inputs", lambda *_a: None)
    materials = SimpleNamespace(ensure_particle_material=None, ensure_surface_material=None)
    monkeypatch.setitem(sys.modules, "fluidSim_warp_blender51.blender.materials", materials)
    monkeypatch.setattr(blender_package, "materials", materials, raising=False)
    positions = np.arange(12, dtype=np.float32).reshape(4, 3)

    class Host:
        solver = _CountingSolver()
        surface_mesh = (positions[:3], np.array([[0, 1, 2]], np.int32))

        def positions_strided(self, _stride):
            readbacks.append("positions")
            return positions

        def output_attributes(self, *_args, **_kwargs):
            return {}

    output.clear_published_points()
    handler.register()
    payload = output.prepare_live_payload(scene, Host())
    output.publish_payload(scene, payload)
    before = resolve(scene, output.PARTICLES_NAME)
    assert output.live_point_count(before) == (4 if render_particles else 0)
    assert output.latest_published_points().particle_count == 4
    assert readbacks == ["positions"]

    # The handler must reject a different scene/domain/output owner, not write
    # the last scene's RAM buffer into whichever output happens to be active.
    other = SimpleNamespace(fluidsim=copy.copy(fs), as_pointer=lambda: 202)
    assert not output.persist_preview_points_for_save(other)
    for field, value in (("domain_object", object()), ("output_collection_name", "Other")):
        original = getattr(fs, field)
        setattr(fs, field, value)
        assert not output.persist_preview_points_for_save(scene)
        setattr(fs, field, original)

    for callback in fake_bpy.app.handlers.save_pre:
        callback(None)
    particle_obj = resolve(scene, output.PARTICLES_NAME)
    assert output.live_point_count(particle_obj) == 4
    assert particle_obj.hide_render is not render_particles
    assert particle_obj.hidden  # the Liquid Preview overlay owns the viewport
    saved_objects = copy.deepcopy(objects)
    for callback in fake_bpy.app.handlers.load_pre:
        callback(None)
    assert output.latest_published_points() is None
    objects = saved_objects
    scene.as_pointer = lambda: 303
    for callback in fake_bpy.app.handlers.load_post:
        callback(None)
    restored = output.latest_published_points()
    assert restored is not None and restored.scene_key == 303
    np.testing.assert_array_equal(restored.positions, positions)
    assert restored.particle_radius == pytest.approx(payload.particle_radius)
    assert readbacks == ["positions"], "saving/reopening must never reacquire the solver"
    assert (fs.show_surface, fs.show_particles) == (not render_particles, render_particles)
    assert resolve(scene, output.PARTICLES_NAME).hide_render is not render_particles
    # An emptied live frame must not resurrect the previous saved cloud.
    positions = np.empty((0, 3), dtype=np.float32)
    output.publish_payload(scene, output.prepare_live_payload(scene, Host()))
    for callback in fake_bpy.app.handlers.save_pre:
        callback(None)
    assert output.live_point_count(resolve(scene, output.PARTICLES_NAME)) == 0
    handler._on_preview_load_pre()
    handler._on_load_post()
    assert output.latest_published_points() is None
    handler.unregister()
    output.clear_published_points()


# --- GPU-resident particles (CUDA -> OpenGL texture path) -----------------

class _WarpParticles:
    def __init__(self, positions, live):
        import warp as wp

        self.position = wp.array(positions, dtype=wp.vec3, device="cpu")
        self._live = live

    def refresh_host_count(self):
        return self._live


class _WarpSolver:
    frame = 4
    settings = SimpleNamespace(voxel_size=.1)

    def __init__(self, positions, live):
        self.particles = _WarpParticles(positions, live)


def test_device_snapshot_packs_strided_live_points_without_readback():
    from fluidSim_warp_blender51.sim.frame_output import (
        HostFrame,
        host_output_operation_counts,
    )

    positions = np.arange(30, dtype=np.float32).reshape(10, 3)
    host = HostFrame(_WarpSolver(positions, live=7))
    before = host_output_operation_counts()["device_readbacks"]
    points = host.device_positions_strided(2, row_width=4, capacity=5)
    assert host_output_operation_counts()["device_readbacks"] == before
    assert points.count == 4 and points.row_width == 4 and points.rows == 1
    assert points.array.shape[0] == 8, "capacity rounded up to whole rows"
    packed = points.array.numpy()
    np.testing.assert_array_equal(packed[:4, :3], positions[0:7:2])
    assert np.all(packed[:4, 3] == 1.0) and np.all(packed[4:] == 0.0)
    np.testing.assert_array_equal(points.numpy(), positions[0:7:2])
    assert host.device_positions_strided(2, row_width=4, capacity=5) is points


def _device_points(count=6, row_width=4):
    from fluidSim_warp_blender51.sim.frame_output import HostFrame

    positions = np.arange(count * 3, dtype=np.float32).reshape(count, 3)
    host = HostFrame(_WarpSolver(positions, live=count))
    return positions, host.device_positions_strided(1, row_width=row_width)


def test_record_carries_device_points_and_reads_back_only_on_request():
    from fluidSim_warp_blender51.blender import output_publication

    positions, points = _device_points()
    payload = dataclasses.replace(
        _payload(particles_visible=False), device_particles=points)
    scene = SimpleNamespace(frame_current=7,
                            fluidsim=SimpleNamespace(liquid_preview_enabled=True))
    record = _publish(output_publication, payload, scene=scene)
    assert record.device_positions is points
    assert record.particle_count == 6
    assert len(record.positions) == 0
    np.testing.assert_array_equal(record.host_positions(), positions)


def test_preview_only_live_frame_stays_on_the_device(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import gpu_source
    from fluidSim_warp_blender51.sim.frame_output import (
        HostFrame,
        host_output_operation_counts,
    )

    scene, domain = _live_scene(True)
    scene.fluidsim.show_particles = False
    monkeypatch.setattr(output_publication, "_domain_settings",
                        lambda _scene: domain)
    monkeypatch.setattr(gpu_source, "available", lambda *_a: True)
    positions = np.ones((64, 3), np.float32)
    host = HostFrame(_WarpSolver(positions, live=50))
    before = host_output_operation_counts()["device_readbacks"]
    payload = output_publication.prepare_live_payload(
        scene, host, publish_surface=False)
    assert host_output_operation_counts()["device_readbacks"] == before
    assert len(payload.particles) == 0
    assert payload.device_particles.count == 50

    monkeypatch.setattr(gpu_source, "available", lambda *_a: False)
    payload = output_publication.prepare_live_payload(
        scene, HostFrame(_WarpSolver(positions, live=50)), publish_surface=False)
    assert payload.device_particles is None and len(payload.particles) == 50


def test_renderer_draws_device_points_from_the_position_texture(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import gpu_source, passes

    log = _install_gpu_double(monkeypatch)
    uploads = []

    class _FakePositions:
        def upload(self, gpu, points):
            uploads.append(points.count)
            return "pos-texture"

        def free(self):
            uploads.append("freed")

    monkeypatch.setattr(gpu_source, "available", lambda *_a: True)
    monkeypatch.setattr(gpu_source, "PositionTexture", _FakePositions)
    _positions, points = _device_points(count=6)
    monkeypatch.setattr(type(points), "numpy",
                        lambda self: pytest.fail("host readback on GPU path"))
    record = dataclasses.replace(
        _publish(output_publication, _payload(particles_visible=False)),
        device_positions=points)
    renderer = passes.LiquidPreviewRenderer()
    for _ in range(3):
        renderer.draw(record, view_matrix=np.eye(4),
                      projection_matrix=_region_data().window_matrix,
                      viewport=(0, 0, 640, 360),
                      settings=passes.PreviewSettings())
    assert uploads == [6], "one GPU copy per frame id"
    assert renderer.gpu_uploads == 1
    index = next(buf for buf in log.vertbufs if "pidx" in buf.filled)
    assert index.length == output_publication._point_capacity_for(6)
    assert index.attributes['pidx'] == {'comp_type': 'I32', 'len': 1, 'fetch_mode': 'INT'}
    assert index.filled['pidx'].dtype == np.int32
    # Float arithmetic would alias particle IDs in supported large scenes.
    assert [kind for kind, name in log.vertex_inputs if name == 'pidx'] == ['INT', 'INT']
    assert not any("pos" in buf.filled for buf in log.vertbufs)
    assert ("range", "POINTS", 6) in log.draws
    renderer.free()
    assert uploads[-1] == "freed"


def test_renderer_falls_back_to_cpu_when_the_gpu_copy_fails(monkeypatch, capsys):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import gpu_source, passes

    log = _install_gpu_double(monkeypatch)

    class _BrokenPositions:
        def upload(self, gpu, points):
            raise RuntimeError("cuGraphicsGLRegisterImage failed")

        def free(self):
            return None

    gpu_source.reset()
    monkeypatch.setattr(gpu_source, "PositionTexture", _BrokenPositions)
    monkeypatch.setattr(gpu_source, "_platform_ok", lambda *_a: True)
    positions, points = _device_points(count=6)
    record = dataclasses.replace(
        _publish(output_publication, _payload(particles_visible=False)),
        device_positions=points)
    renderer = passes.LiquidPreviewRenderer()
    try:
        renderer.draw(record, view_matrix=np.eye(4),
                      projection_matrix=_region_data().window_matrix,
                      viewport=(0, 0, 640, 360),
                      settings=passes.PreviewSettings())
        vbo = next(buf for buf in log.vertbufs if "pos" in buf.filled)
        np.testing.assert_array_equal(vbo.filled["pos"][:6], positions)
        assert "register" in gpu_source.disabled_reason().lower()
        assert not gpu_source.available()
        assert "using CPU upload" in capsys.readouterr().out
    finally:
        renderer.free()
        gpu_source.reset()


def test_should_defer_render_surface_in_preview_and_off_modes(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    domain = SimpleNamespace(surface_enabled=True)
    monkeypatch.setattr(output_publication, "_domain_settings", lambda _s: domain)
    monkeypatch.setattr(output_publication, "_live_deferral_active", lambda _s: True)
    scene = SimpleNamespace(
        fluidsim=SimpleNamespace(
            liquid_display_mode="PREVIEW",
            liquid_preview_enabled=True,
            show_surface=False,
        )
    )
    assert output_publication.should_defer_render_surface(scene) is True

    scene.fluidsim.liquid_display_mode = "OFF"
    assert output_publication.should_defer_render_surface(scene) is True

    scene.fluidsim.liquid_display_mode = "SURFACE"
    assert output_publication.should_defer_render_surface(scene) is False

    scene.fluidsim.liquid_display_mode = "PARTICLES"
    assert output_publication.should_defer_render_surface(scene) is True

    scene.fluidsim.liquid_display_mode = "PREVIEW"
    monkeypatch.setattr(output_publication, "_live_deferral_active", lambda _s: False)
    assert output_publication.should_defer_render_surface(scene) is False


def test_vulkan_platform_ok_and_renderer_selects_vulkan_position_texture(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.blender.liquid_preview import gpu_source, passes

    fake_gpu_vk = SimpleNamespace(
        platform=SimpleNamespace(backend_type_get=lambda: "VULKAN")
    )
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(gpu_source, "_vulkan_sdk_available", lambda: True)
    assert gpu_source.backend_type(fake_gpu_vk) == "VULKAN"
    assert gpu_source._platform_ok(fake_gpu_vk) is True

    monkeypatch.setattr(gpu_source, "_vulkan_sdk_available", lambda: False)
    assert gpu_source._platform_ok(fake_gpu_vk) is False

    log = _install_gpu_double(monkeypatch)
    sys.modules["gpu"].platform = SimpleNamespace(backend_type_get=lambda: "VULKAN")
    uploads = []

    class _FakeVulkanPositions:
        def upload(self, gpu, points):
            uploads.append(("vk", points.count))
            return "vk-pos-texture"

        def free(self):
            uploads.append(("vk", "freed"))

    monkeypatch.setattr(gpu_source, "available", lambda *_a: True)
    monkeypatch.setattr(gpu_source, "VulkanPositionTexture", _FakeVulkanPositions)
    monkeypatch.setattr(
        gpu_source,
        "PositionTexture",
        lambda: pytest.fail("OpenGL PositionTexture should not be used on VULKAN"),
    )
    _positions, points = _device_points(count=8)
    record = dataclasses.replace(
        _publish(output_publication, _payload(particles_visible=False)),
        device_positions=points,
    )
    renderer = passes.LiquidPreviewRenderer()
    renderer.draw(
        record,
        view_matrix=np.eye(4),
        projection_matrix=_region_data().window_matrix,
        viewport=(0, 0, 640, 360),
        settings=passes.PreviewSettings(),
    )
    assert uploads == [("vk", 8)]
    assert renderer.gpu_uploads == 1
    assert ("range", "POINTS", 8) in log.draws
    renderer.free()
    assert uploads[-1] == ("vk", "freed")


def test_vulkan_position_texture_upload_and_quarantine(monkeypatch):
    from fluidSim_warp_blender51.blender.liquid_preview import gpu_source
    from fluidSim_warp_blender51.blender.sdk_interop import TexturePacket

    gpu_source.reset()
    gpu_source._QUARANTINED.clear()
    published = []
    close_result = ["completed"]

    class _FakeTransport:
        def __init__(self, capacity):
            self.capacity = capacity
            self.closed = False

        def publish(self, positions, count, step=1):
            published.append((self.capacity, count, step, positions))
            return True

        def frame(self):
            return TexturePacket(
                texture="vk-tex",
                count=published[-1][1],
                width=2048,
                height=1,
                revision=0,
                generation=1,
            )

        def close(self):
            self.closed = True
            return close_result[0]

    class _FakeArray:
        def __init__(self, n):
            self.shape = (n,)
            self.device = SimpleNamespace(is_cuda=True)

    fake_wp = SimpleNamespace(
        vec3="vec3",
        vec4="vec4",
        array=lambda dtype=None: dtype,
        kernel=lambda fn: fn,
        empty=lambda n, dtype=None, device=None: _FakeArray(n),
        launch=lambda kernel, dim=0, inputs=(), device=None: None,
    )
    monkeypatch.setitem(sys.modules, "warp", fake_wp)

    vk_pos = gpu_source.VulkanPositionTexture(transport_factory=_FakeTransport)
    points = SimpleNamespace(array=_FakeArray(2048), count=12, row_width=2048, rows=1)
    try:
        tex = vk_pos.upload(None, points)
        assert tex == "vk-tex"
        assert vk_pos.size == (2048, 1)
        assert vk_pos.copies == 1
        assert published[0][0] == 2048 and published[0][1] == 12
        vk_pos.free()
        assert vk_pos not in gpu_source._QUARANTINED

        # Non-completed close must quarantine the transport and disable GPU path.
        close_result[0] = "pending"
        vk_pos.upload(None, points)
        with pytest.raises(RuntimeError, match="pending"):
            vk_pos.free()
        assert vk_pos in gpu_source._QUARANTINED
        assert not gpu_source.available()
    finally:
        gpu_source._QUARANTINED.clear()
        gpu_source.reset()
