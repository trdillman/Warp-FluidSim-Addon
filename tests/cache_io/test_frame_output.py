from types import SimpleNamespace

import numpy as np
import pytest
import warp as wp

from fluidSim_warp_blender51.sim.frame_output import (
    CacheFramePayload,
    HostFrame,
    _live_numpy,
)
from settings_doubles import split_settings


@pytest.fixture
def bpy_stub(monkeypatch):
    """Let ``output_publication`` import ``scene_bridge`` outside Blender.

    Without this the live-payload tests only passed when an earlier test file
    happened to leave ``scene_bridge`` cached in ``sys.modules``. A real
    ``bpy`` (when present) is kept.
    """
    import sys
    import types

    monkeypatch.setitem(
        sys.modules, "bpy", sys.modules.get("bpy", types.ModuleType("bpy")))


class _Array:
    def __init__(self, value, calls, name):
        self.value = np.asarray(value)
        self.calls = calls
        self.name = name

    def __getitem__(self, item):
        return _Array(self.value[item], self.calls, self.name)

    def numpy(self):
        self.calls[self.name] = self.calls.get(self.name, 0) + 1
        return self.value


class _TransferSpyArray:
    def __init__(self, value, transfers):
        self.value = np.asarray(value)
        self.transfers = transfers

    def __getitem__(self, item):
        return _TransferSpyArray(self.value[item], self.transfers)

    @property
    def dtype(self):
        return self.value.dtype

    @property
    def shape(self):
        return self.value.shape

    def numpy(self):
        self.transfers.append(len(self.value))
        return self.value


def _solver(calls):
    attrs = {name: _Array([1, 2], calls, name) for name in
             ("age", "life", "temperature", "viscosity", "density",
              "time_offset")}
    particles = SimpleNamespace(
        host_count=2,
        refresh_host_count=lambda: 2,
        position=_Array([[1, 2, 3], [4, 5, 6]], calls, "positions"),
        velocity=_Array([[.1, .2, .3], [.4, .5, .6]], calls, "velocities"),
        time_offset=_Array([0, .5], calls, "time_offset"),
        attr=lambda name: attrs[name],
    )
    whitewater = SimpleNamespace(
        host_count=2,
        refresh_host_count=lambda: 2,
        position=_Array([[1, 2, 3], [4, 5, 6]], calls, "whitewater"),
        velocity=_Array([[.1, .2, .3], [.4, .5, .6]], calls, "whitewater_velocity"),
        age=_Array([1, 2], calls, "whitewater_age"),
        life=_Array([3, 4], calls, "whitewater_life"),
        type=_Array([0, 1], calls, "whitewater_type"),
    )
    solver = SimpleNamespace(frame=4, particles=particles, whitewater=whitewater)
    solver.surface_mesh = lambda: calls.__setitem__(
        "surface", calls.get("surface", 0) + 1) or (
            np.zeros((1, 3), np.float32), np.zeros((1, 3), np.int32))
    return solver


def test_host_frame_reads_each_requested_output_once_and_nothing_eagerly():
    from fluidSim_warp_blender51.sim.frame_output import (
        host_output_operation_counts,
    )

    calls = {}
    host_output_operation_counts(reset=True)
    frame = HostFrame(_solver(calls))

    frame.positions
    frame.positions
    frame.velocities
    frame.surface_mesh
    frame.surface_mesh
    frame.particle_attr("age")
    frame.particle_attr("age")

    assert calls == {"positions": 1, "velocities": 1, "surface": 1, "age": 1}
    assert host_output_operation_counts() == {
        "host_frame_constructions": 1,
        "device_readbacks": 3,
        "surface_extractions": 1,
    }


@pytest.mark.parametrize("live_count", [0, 2, 4])
@pytest.mark.parametrize(
    ("accessor", "source"),
    [
        ("velocities", np.arange(12, dtype=np.float32).reshape(4, 3)),
        ("whitewater", np.arange(12, dtype=np.float32).reshape(4, 3)),
        ("particle_attr", np.arange(4, dtype=np.int32)),
        ("whitewater_attr", np.arange(4, dtype=np.int16)),
    ],
)
def test_host_frame_transfers_only_each_live_device_prefix(
        live_count, accessor, source):
    transfers = []
    particles = SimpleNamespace(
        refresh_host_count=lambda: live_count,
        velocity=_TransferSpyArray(source, transfers),
        attr=lambda _name: _TransferSpyArray(source, transfers),
    )
    whitewater = SimpleNamespace(
        refresh_host_count=lambda: live_count,
        position=_TransferSpyArray(source, transfers),
        value=_TransferSpyArray(source, transfers),
    )
    frame = HostFrame(SimpleNamespace(
        frame=1, particles=particles, whitewater=whitewater))

    if accessor == "particle_attr":
        actual = frame.particle_attr("value")
    elif accessor == "whitewater_attr":
        actual = frame.whitewater_attr("value")
    else:
        actual = getattr(frame, accessor)
    expected = np.ascontiguousarray(source[:live_count])

    np.testing.assert_array_equal(actual, expected)
    assert actual.dtype == expected.dtype
    assert actual.shape == expected.shape
    assert actual.tobytes() == expected.tobytes()
    assert transfers == ([] if live_count == 0 else [live_count])

    if live_count:
        assert not np.shares_memory(actual, source[live_count:])

    if accessor == "particle_attr":
        assert frame.particle_attr("value") is actual
    elif accessor == "whitewater_attr":
        assert frame.whitewater_attr("value") is actual
    else:
        assert getattr(frame, accessor) is actual
    assert transfers == ([] if live_count == 0 else [live_count])


@pytest.mark.parametrize("accessor", ["particle_attr", "whitewater_attr"])
@pytest.mark.parametrize("live_count, expected_readbacks", [(0, 0), (2, 1)])
def test_attribute_readback_accounting_counts_only_nonempty_device_transfers(
        accessor, live_count, expected_readbacks):
    from fluidSim_warp_blender51.sim.frame_output import (
        host_output_operation_counts,
    )

    source = _TransferSpyArray(np.arange(4, dtype=np.float32), [])
    particles = SimpleNamespace(
        refresh_host_count=lambda: live_count,
        attr=lambda _name: source,
    )
    whitewater = SimpleNamespace(
        refresh_host_count=lambda: live_count,
        value=source,
    )
    frame = HostFrame(SimpleNamespace(
        frame=1, particles=particles, whitewater=whitewater))

    host_output_operation_counts(reset=True)
    getattr(frame, accessor)("value")

    assert host_output_operation_counts()["device_readbacks"] == expected_readbacks


@pytest.mark.parametrize(
    ("warp_dtype", "expected_shape", "expected_dtype"),
    [
        (wp.float32, (0,), np.float32),
        (wp.int32, (0,), np.int32),
        (wp.vec3, (0, 3), np.float32),
    ],
)
def test_live_numpy_zero_prefix_preserves_warp_shape_and_dtype(
        warp_dtype, expected_shape, expected_dtype):
    values = wp.zeros(4, dtype=warp_dtype, device="cpu")

    actual = _live_numpy(values, 0)

    assert actual.shape == expected_shape
    assert actual.dtype == expected_dtype


def test_new_host_frame_rereads_requested_outputs():
    calls = {}
    solver = _solver(calls)
    HostFrame(solver).positions
    solver.frame += 1
    HostFrame(solver).positions
    assert calls == {"positions": 2}


def test_disabled_attribute_inventory_performs_no_host_readback():
    calls = {}
    frame = HostFrame(_solver(calls))

    assert frame.output_attributes(SimpleNamespace(), "particles") == {}
    assert calls == {}


def test_surface_velocity_speed_and_motion_share_two_device_readbacks():
    from fluidSim_warp_blender51.sim.attributes import OUTPUT_TOGGLE_NAMES
    from fluidSim_warp_blender51.sim.frame_output import (
        host_output_operation_counts,
    )

    calls = {}
    solver = _solver(calls)
    solver.settings = SimpleNamespace(
        voxel_size=0.1, frame_rate=24.0, time_scale=1.0)
    settings = SimpleNamespace()
    for key, property_name in OUTPUT_TOGGLE_NAMES["surface"].items():
        setattr(settings, property_name, key in {"velocity", "speed", "motion"})
    frame = HostFrame(solver)
    host_output_operation_counts(reset=True)

    attributes = frame.output_attributes(
        settings,
        "surface",
        positions=np.array([[0.0, 0.0, 0.0]], dtype=np.float32),
    )

    assert set(attributes) == {"velocity", "speed", "motion"}
    assert calls == {"positions": 1, "velocities": 1}
    assert host_output_operation_counts()["device_readbacks"] == 2
    assert frame.surface_attribute_transfer_counts() == {
        "sample_gathers": 0,
        "hash_grid_builds": 0,
        "local_lookups": 0,
        "fallback_launches": 0,
        "gathers": 0,
        "readbacks": 0,
    }


def test_surface_velocity_samples_mac_grid_with_one_device_readback(cuda_device):

    from fluidSim_warp_blender51.sim.fields import (
        MacVelocityField,
        SparseGrid,
    )
    from fluidSim_warp_blender51.sim.frame_output import (
        host_output_operation_counts,
    )

    device = cuda_device
    grid = SparseGrid(
        origin=(0.0, 0.0, 0.0), size=(0.8, 0.8, 0.8),
        voxel_size=0.1, leaf_capacity=4, device=device)
    grid.begin_topology()
    grid.mark_world_box((0.0, 0.0, 0.0), (0.79, 0.79, 0.79))
    assert grid.finalize_topology() == 1
    velocity = MacVelocityField(grid)
    for array, value in zip(
            (velocity.u, velocity.v, velocity.w), (1.0, 2.0, 3.0)):
        array.fill_(value)
    for weights in (velocity.wu, velocity.wv, velocity.ww):
        weights.fill_(1.0)
    solver = SimpleNamespace(
        device=device, grid=grid, vel=velocity,
        settings=SimpleNamespace(voxel_size=0.1),
    )
    frame = HostFrame(solver)
    host_output_operation_counts(reset=True)

    values = frame.surface_velocity(
        np.array([[0.35, 0.35, 0.35]], dtype=np.float32))

    np.testing.assert_allclose(values, [[1.0, 2.0, 3.0]], atol=1.0e-5)
    assert host_output_operation_counts()["device_readbacks"] == 1


def test_surface_velocity_and_nearest_channels_share_one_target_upload(
        cuda_device, monkeypatch):
    """P18: velocity-family and nearest-transfer surface channels uploaded the
    same surface vertices to the device twice per published frame."""
    import warp as wp

    from fluidSim_warp_blender51.sim import frame_output
    from fluidSim_warp_blender51.sim.attributes import OUTPUT_TOGGLE_NAMES
    from fluidSim_warp_blender51.sim.fields import MacVelocityField, SparseGrid

    device = cuda_device
    real_wp = frame_output.wp
    uploads = []

    class _ArrayMeta(type):
        def __instancecheck__(cls, obj):
            return isinstance(obj, real_wp.array)

    class _CountingArray(metaclass=_ArrayMeta):
        def __new__(cls, data=None, *args, **kwargs):
            if isinstance(data, np.ndarray) and kwargs.get("dtype") is real_wp.vec3:
                uploads.append(len(data))
            return real_wp.array(data, *args, **kwargs)

    class _WarpSpy:
        array = _CountingArray

        def __getattr__(self, name):
            return getattr(real_wp, name)

    def solver():
        grid = SparseGrid(
            origin=(0.0, 0.0, 0.0), size=(0.8, 0.8, 0.8),
            voxel_size=0.1, leaf_capacity=4, device=device)
        grid.begin_topology()
        grid.mark_world_box((0.0, 0.0, 0.0), (0.79, 0.79, 0.79))
        assert grid.finalize_topology() == 1
        velocity = MacVelocityField(grid)
        for array, value in zip((velocity.u, velocity.v, velocity.w), (1.0, 2.0, 3.0)):
            array.fill_(value)
        for weights in (velocity.wu, velocity.wv, velocity.ww):
            weights.fill_(1.0)
        positions = np.array([[0.1, 0.1, 0.1], [0.6, 0.6, 0.6]], np.float32)
        ages = wp.array(np.array([5.0, 9.0], np.float32), dtype=wp.float32, device=device)
        particles = SimpleNamespace(
            position=wp.array(positions, dtype=wp.vec3, device=device),
            velocity=wp.zeros(2, dtype=wp.vec3, device=device),
            refresh_host_count=lambda: 2,
            attr=lambda _name: ages,
        )
        return SimpleNamespace(
            frame=1, device=device, grid=grid, vel=velocity, particles=particles,
            settings=SimpleNamespace(voxel_size=0.1, frame_rate=24.0, time_scale=1.0))

    def toggles(enabled):
        settings = SimpleNamespace()
        for key, name in OUTPUT_TOGGLE_NAMES["surface"].items():
            setattr(settings, name, key in enabled)
        return settings

    verts = np.array([[0.15, 0.15, 0.15], [0.55, 0.55, 0.55]], np.float32)
    expected_velocity = HostFrame(solver()).output_attributes(
        toggles({"velocity"}), "surface", positions=verts)["velocity"]
    expected_age = HostFrame(solver()).output_attributes(
        toggles({"age"}), "surface", positions=verts)["age"]

    monkeypatch.setattr(frame_output, "wp", _WarpSpy())
    combined = HostFrame(solver()).output_attributes(
        toggles({"velocity", "age"}), "surface", positions=verts)

    assert uploads == [len(verts)], "surface targets uploaded more than once"
    np.testing.assert_array_equal(combined["velocity"], expected_velocity)
    np.testing.assert_array_equal(combined["age"], expected_age)


def test_opt_in_surface_particle_channels_share_one_gpu_nearest_map():
    """Every enabled nearest channel must reuse one device lookup per frame."""
    import warp as wp

    from fluidSim_warp_blender51.sim.attributes import OUTPUT_TOGGLE_NAMES
    from fluidSim_warp_blender51.sim.frame_output import (
        host_output_operation_counts,
    )

    device = "cpu"
    positions = np.array(
        [[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [4.0, 0.0, 0.0]],
        dtype=np.float32,
    )
    channel_values = {
        "age": (np.array([1, 2, 3], dtype=np.float32), wp.float32),
        "life": (np.array([4, 5, 6], dtype=np.float32), wp.float32),
        "color": (
            np.array(
                [[1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 1, 1]],
                dtype=np.float32,
            ),
            wp.vec4,
        ),
        "source_id": (np.array([7, 8, 9], dtype=np.int32), wp.int32),
        "viscosity": (
            np.array([0.1, 0.2, 0.3], dtype=np.float32),
            wp.float32,
        ),
        "density": (
            np.array([10, 20, 30], dtype=np.float32),
            wp.float32,
        ),
    }
    channels = {
        key: wp.array(values, dtype=dtype, device=device)
        for key, (values, dtype) in channel_values.items()
    }
    particles = SimpleNamespace(
        position=wp.array(positions, dtype=wp.vec3, device=device),
        velocity=wp.zeros(3, dtype=wp.vec3, device=device),
        refresh_host_count=lambda: 3,
        attr=lambda name: channels[name],
    )
    solver = SimpleNamespace(
        frame=1,
        device=device,
        particles=particles,
        grid=None,
        vel=None,
        settings=SimpleNamespace(
            voxel_size=0.5, frame_rate=24.0, time_scale=1.0
        ),
    )
    settings = SimpleNamespace()
    nearest_keys = {
        "vorticity",
        "age",
        "lifetime",
        "color",
        "source_id",
        "viscosity",
        "density",
    }
    for key, property_name in OUTPUT_TOGGLE_NAMES["surface"].items():
        setattr(settings, property_name, key in nearest_keys)
    frame = HostFrame(solver)
    host_output_operation_counts(reset=True)

    surface_positions = np.array(
        [[0.1, 0.0, 0.0], [3.9, 0.0, 0.0]], np.float32
    )
    attributes = frame.output_attributes(
        settings,
        "surface",
        positions=surface_positions,
    )
    repeated = frame.output_attributes(
        settings, "surface", positions=surface_positions
    )

    assert np.array_equal(attributes["vorticity"], np.zeros((2, 3), np.float32))
    assert np.array_equal(attributes["age"], np.array([1, 3], np.float32))
    assert np.array_equal(attributes["lifetime"], np.array([4, 6], np.float32))
    assert np.array_equal(
        attributes["color"],
        np.array([[1, 0, 0, 1], [0, 0, 1, 1]], np.float32),
    )
    assert np.array_equal(attributes["source_id"], np.array([7, 9], np.int32))
    assert np.array_equal(attributes["viscosity"], np.array([0.1, 0.3], np.float32))
    assert np.array_equal(attributes["density"], np.array([10, 30], np.float32))
    assert all(
        attributes[key].tobytes() == repeated[key].tobytes()
        for key in attributes
    )
    assert repeated is attributes
    assert frame.surface_attribute_transfer_counts() == {
        "sample_gathers": 1,
        "hash_grid_builds": 1,
        "local_lookups": 1,
        "fallback_launches": 1,
        "gathers": 7,
        "readbacks": 7,
    }
    assert host_output_operation_counts()["device_readbacks"] == 7

    wp.copy(
        channels["age"],
        wp.array(np.array([11, 12, 13], np.float32), dtype=float, device=device),
    )
    frame.invalidate_surface()
    refreshed = frame.output_attributes(
        settings, "surface", positions=surface_positions
    )

    assert np.array_equal(refreshed["age"], np.array([11, 13], np.float32))
    refreshed_counts = frame.surface_attribute_transfer_counts()
    assert refreshed_counts["hash_grid_builds"] == 2
    assert refreshed_counts["local_lookups"] == 2
    assert refreshed_counts["gathers"] == 14
    assert refreshed_counts["readbacks"] == 14
    assert host_output_operation_counts()["device_readbacks"] == 14


def test_surface_transfer_buffers_persist_across_host_frames():
    """Frame invalidation must rebuild content without reallocating buffers."""
    import warp as wp

    from fluidSim_warp_blender51.sim.attributes import OUTPUT_TOGGLE_NAMES

    age = wp.array(np.array([2.0], np.float32), dtype=float, device="cpu")
    particles = SimpleNamespace(
        position=wp.array(
            np.array([[0.0, 0.0, 0.0]], np.float32),
            dtype=wp.vec3,
            device="cpu",
        ),
        velocity=wp.zeros(1, dtype=wp.vec3, device="cpu"),
        refresh_host_count=lambda: 1,
        attr=lambda name: age if name == "age" else None,
    )
    solver = SimpleNamespace(
        frame=1,
        device="cpu",
        particles=particles,
        grid=None,
        vel=None,
        settings=SimpleNamespace(
            voxel_size=0.5, frame_rate=24.0, time_scale=1.0
        ),
    )
    settings = SimpleNamespace()
    for key, property_name in OUTPUT_TOGGLE_NAMES["surface"].items():
        setattr(settings, property_name, key == "age")
    targets = np.array([[0.0, 0.0, 0.0]], np.float32)

    HostFrame(solver).output_attributes(
        settings, "surface", positions=targets
    )
    first_transfer = solver.surface_attribute_transfer
    first_sample_buffer = first_transfer._sampled
    solver.frame += 1
    HostFrame(solver).output_attributes(
        settings, "surface", positions=targets
    )

    assert solver.surface_attribute_transfer is first_transfer
    assert solver.surface_attribute_transfer._sampled is first_sample_buffer
    counts = first_transfer.operation_counts()
    assert counts["hash_grid_builds"] == 2
    assert counts["local_lookups"] == 2


def test_each_attribute_refreshes_stale_host_count_when_requested_first():
    calls = {}
    solver = _solver(calls)
    solver.particles.host_count = 0
    solver.whitewater.host_count = 0
    refreshes = {"particles": 0, "whitewater": 0}
    solver.particles.refresh_host_count = lambda: (
        refreshes.__setitem__("particles", refreshes["particles"] + 1) or 2)
    solver.whitewater.refresh_host_count = lambda: (
        refreshes.__setitem__("whitewater", refreshes["whitewater"] + 1) or 2)

    frame = HostFrame(solver)

    assert len(frame.velocities) == 2
    assert len(frame.particle_attr("age")) == 2
    assert len(frame.whitewater_attr("age")) == 2
    assert refreshes == {"particles": 1, "whitewater": 1}


def test_host_frame_owns_live_surface_publication_cadence():
    solver = _solver({})

    assert HostFrame(solver).should_publish_surface(4)
    solver.frame = 5
    assert not HostFrame(solver).should_publish_surface(4)
    solver.frame = 8
    assert HostFrame(solver).should_publish_surface(4)
    assert HostFrame(solver).should_publish_surface(1)


def test_solver_reset_invalidates_frame_zero_host_snapshot():
    from fluidSim_warp_blender51.sim.solver import FluidSolver

    calls = {}
    solver = FluidSolver.__new__(FluidSolver)
    solver.frame = 0
    solver._host_frame_cache = None
    solver.settings = SimpleNamespace()
    solver.particles = SimpleNamespace(
        clear=lambda: None, host_count=1, refresh_host_count=lambda: 1,
        position=_Array([[1, 2, 3]], calls, "positions"),
        optional_channels=(),
    )
    solver.whitewater = SimpleNamespace(clear=lambda: None)
    solver.churn = SimpleNamespace(zero=lambda: None)
    solver.grid = SimpleNamespace(
        active_voxel_count=0, begin_topology=lambda: None,
        finalize_topology=lambda: None)
    solver.surface = SimpleNamespace(reset=lambda: None, invalidate_particle_state=lambda: None)

    original = solver.host_frame()
    _ = original.positions
    assert solver.owns_host_frame(original)
    solver.reset()
    assert not solver.owns_host_frame(original)
    _ = solver.host_frame().positions

    assert solver.frame == 0
    assert calls["positions"] == 2


def test_viewport_frame_module_does_not_require_blender_runtime(monkeypatch):
    import builtins
    import importlib
    import sys

    real_import = builtins.__import__

    def import_without_bpy(name, *args, **kwargs):
        if name == "bpy":
            raise ModuleNotFoundError("blocked by host-Python boundary test")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_bpy)
    sys.modules.pop("fluidSim_warp_blender51.blender.output_publication", None)
    output_publication = importlib.import_module("fluidSim_warp_blender51.blender.output_publication")

    assert output_publication.prepare_live_payload.__name__ == "prepare_live_payload"


def _live_settings(**overrides):
    values = {
        "show_particles": True,
        "particle_display_fraction": 0.5,
        "particle_display_scale": 1.0,
        "particle_attribute_mode": "NONE",
        "show_whitewater": True,
        "whitewater_enabled": True,
        "whitewater_output_mode": "COMBINED",
        "whitewater_display_scale": 1.0,
        "whitewater_attribute_mode": "NONE",
        "show_surface": True,
        "surface_enabled": True,
        "surface_attribute_mode": "NONE",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


class _LiveAttributeHost:
    solver = SimpleNamespace(settings=SimpleNamespace(voxel_size=0.1))
    whitewater = np.array([[0.0, 0.0, 0.0]], dtype=np.float32)
    surface_mesh = (
        np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]], dtype=np.float32),
        np.zeros((0, 3), dtype=np.int32),
    )

    def __init__(self, attributes=None):
        self.attribute_calls = []
        self.attribute_settings = []
        self.attributes = attributes if attributes is not None else {
            "particles": {"age": np.array([4.0], dtype=np.float32)},
            "whitewater": {
                "velocity": np.array([[1.0, 0.0, 0.0]], dtype=np.float32),
            },
            "surface": {
                "velocity": np.array(
                    [[1.0, 0.0, 0.0], [2.0, 0.0, 0.0]], dtype=np.float32),
                "motion": np.array(
                    [[0.1, 0.0, 0.0], [0.2, 0.0, 0.0]], dtype=np.float32),
            },
        }

    def positions_strided(self, _step):
        return np.array([[0.0, 0.0, 0.0]], dtype=np.float32)

    def whitewater_strided(self, _step):
        return self.whitewater

    def output_attributes(self, settings, output_kind, **kwargs):
        self.attribute_settings.append(settings)
        self.attribute_calls.append((output_kind, kwargs))
        return self.attributes.get(output_kind, {})


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_schema_comes_from_domain_when_scene_mirror_is_poisoned():
    from fluidSim_warp_blender51.blender import output_publication

    calls = {}
    domain_settings = _live_settings(
        particles_attribute_age=True,
        whitewater_attribute_velocity=True,
        surface_enabled=False,
    )
    scene_settings = _live_settings(
        particles_attribute_age=False,
        particles_attribute_speed=True,
        whitewater_attribute_velocity=False,
        whitewater_attribute_age=True,
        show_surface=False,
    )
    scene_settings.domain_object = SimpleNamespace(
        fluidsim_domain=domain_settings)
    scene = SimpleNamespace(fluidsim=scene_settings)
    solver = _solver(calls)
    solver.settings = SimpleNamespace(voxel_size=0.1)
    host = HostFrame(solver)

    payload = output_publication.prepare_live_payload(scene, host)

    assert tuple(payload.particle_attributes) == ("age",)
    np.testing.assert_array_equal(
        payload.particle_attributes["age"], np.array([1]))
    assert tuple(payload.whitewater_attributes) == ("velocity", "type")
    np.testing.assert_array_equal(
        payload.whitewater_attributes["velocity"],
        np.array([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]], dtype=np.float32),
    )
    np.testing.assert_array_equal(
        payload.whitewater_attributes["type"], np.array([0, 1]))
    assert payload.surface_attributes == {}


@pytest.mark.blender
def test_output_preparation_uses_domain_owned_point_attribute_inventory(
        monkeypatch):
    pytest.importorskip("bpy")
    from fluidSim_warp_blender51.blender import output_publication

    domain_settings = _live_settings(
        particles_attribute_age=True,
        whitewater_attribute_velocity=True,
    )
    scene_settings = _live_settings(
        particles_attribute_age=False,
        particles_attribute_speed=True,
        whitewater_attribute_velocity=False,
        whitewater_attribute_age=True,
    )
    scene_settings.domain_object = SimpleNamespace(
        fluidsim_domain=domain_settings)
    scene = SimpleNamespace(fluidsim=scene_settings)
    calls = []

    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)
    monkeypatch.setattr(
        output_publication, "_ensure_object",
        lambda *_args, **_kwargs: SimpleNamespace())
    monkeypatch.setattr(
        output_publication, "_ensure_point_object",
        lambda _scene, name, keys=(): calls.append((name, tuple(keys)))
        or SimpleNamespace())
    monkeypatch.setattr(
        output_publication, "_ensure_material", lambda *_args, **_kwargs: None)

    output_publication.ensure_output_shells(scene)
    shell_calls = list(calls)
    calls.clear()
    output_publication.prepare_outputs(scene)

    expected_particles = ("age",)
    expected_whitewater = ("velocity", "type")
    assert shell_calls == [
        (output_publication.PARTICLES_NAME, expected_particles),
        (output_publication.WHITEWATER_NAME, expected_whitewater),
        (output_publication.FOAM_NAME, expected_whitewater),
        (output_publication.BUBBLES_NAME, expected_whitewater),
        (output_publication.SPRAY_NAME, expected_whitewater),
    ]
    assert calls == [
        (output_publication.PARTICLES_NAME, expected_particles),
        (output_publication.WHITEWATER_NAME, expected_whitewater),
    ]


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_gathers_enabled_attributes_for_visible_outputs():
    from fluidSim_warp_blender51.blender import output_publication

    host = _LiveAttributeHost()
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=split_settings(_live_settings())), host)

    assert len(host.attribute_calls) == 3
    calls = dict(host.attribute_calls)
    assert set(calls) == {"particles", "whitewater", "surface"}
    assert calls["particles"] == {"stride": 2}
    assert calls["whitewater"] == {"stride": 1}
    np.testing.assert_array_equal(
        calls["surface"]["positions"], host.surface_mesh[0])
    assert set(payload.surface_attributes) == {"velocity", "motion"}
    assert set(payload.particle_attributes) == {"age"}
    assert set(payload.whitewater_attributes) == {"velocity"}


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_reads_attribute_inventory_from_designated_domain():
    from fluidSim_warp_blender51.blender import output_publication

    fs = split_settings(_live_settings(
        particles_attribute_age=True,
        whitewater_attribute_velocity=True,
        surface_attribute_velocity=True,
    ))
    fs.particles_attribute_age = False
    fs.whitewater_attribute_velocity = False
    fs.surface_attribute_velocity = False
    host = _LiveAttributeHost()

    output_publication.prepare_live_payload(SimpleNamespace(fluidsim=fs), host)

    assert len(host.attribute_settings) == 3
    for item in host.attribute_settings:
        assert item.particles_attribute_age is True
        assert item.whitewater_attribute_velocity is True
        assert item.surface_attribute_velocity is True


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_never_requests_a_channel_the_solver_did_not_admit():
    """Review item B06: ticking Color mid-run killed the live session.

    Attribute toggles are RESET-tier, so the running solver has not allocated
    a newly ticked channel; the live payload asked for it anyway and the
    readback raised. Unticking still applies immediately.
    """
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.sim.attributes import enabled_attribute_keys

    fs = split_settings(_live_settings(
        particles_attribute_age=True, particles_attribute_color=True,
        export_attributes=True))
    host = _LiveAttributeHost()
    host.solver = SimpleNamespace(settings=SimpleNamespace(
        voxel_size=0.1, export_attributes=True,
        particles_attribute_age=True, particles_attribute_color=False))
    requested = []
    original = host.output_attributes

    def strict_output_attributes(settings, output_kind, **kwargs):
        keys = enabled_attribute_keys(settings, output_kind)
        requested.append((output_kind, keys))
        if output_kind == "particles" and "color" in keys:
            raise RuntimeError("enabled particle attribute 'color' is not allocated")
        return original(settings, output_kind, **kwargs)

    host.output_attributes = strict_output_attributes
    output_publication.prepare_live_payload(SimpleNamespace(fluidsim=fs), host)

    assert ("particles", ("age",)) in requested

    domain = fs.domain_object.fluidsim_domain
    domain.particles_attribute_age = False
    requested.clear()
    output_publication.prepare_live_payload(SimpleNamespace(fluidsim=fs), host)
    assert ("particles", ()) in requested


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_canonicalizes_selected_visualization_channel(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    expected = np.array([3.0, 4.0], dtype=np.float32)
    monkeypatch.setattr(
        output_publication, "_surface_values",
        lambda _solver, _mode, _positions, host=None: expected,
    )
    host = _LiveAttributeHost(attributes={})
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=split_settings(_live_settings(
            show_particles=False,
            show_whitewater=False,
            surface_attribute_mode="SPEED",
        ))),
        host,
    )

    assert set(payload.surface_attributes) == {"speed"}
    np.testing.assert_array_equal(payload.surface_attributes["speed"], expected)


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_preserves_non_schema_visualization_without_publishing_it(
        monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    expected = np.array([3.0, 4.0], dtype=np.float32)
    monkeypatch.setattr(
        output_publication, "_surface_values",
        lambda _solver, _mode, _positions, host=None: expected,
    )
    host = _LiveAttributeHost(attributes={})
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=split_settings(_live_settings(
            show_particles=False,
            show_whitewater=False,
            surface_attribute_mode="HEIGHT",
        ))),
        host,
    )

    np.testing.assert_array_equal(
        output_publication._selected_attribute_values(
            payload.surface_attributes, payload.surface_attribute_mode),
        expected,
    )
    assert output_publication._phase3_attribute_map(
        payload.surface_attributes) == {}


@pytest.mark.usefixtures("bpy_stub")
def test_live_payload_reuses_enabled_selected_channel(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    def unexpected_recompute(*_args, **_kwargs):
        raise AssertionError("enabled selected channel must be reused")

    monkeypatch.setattr(output_publication, "_surface_values", unexpected_recompute)
    expected = np.array([7.0, 8.0], dtype=np.float32)
    host = _LiveAttributeHost(attributes={"surface": {"speed": expected}})
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=split_settings(_live_settings(
            show_particles=False,
            show_whitewater=False,
            surface_attribute_mode="SPEED",
        ))),
        host,
    )

    assert set(payload.surface_attributes) == {"speed"}
    np.testing.assert_array_equal(payload.surface_attributes["speed"], expected)


@pytest.mark.usefixtures("bpy_stub")
def test_hidden_live_outputs_do_not_request_attributes():
    from fluidSim_warp_blender51.blender import output_publication

    host = _LiveAttributeHost()
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=_live_settings(
            show_particles=False,
            show_whitewater=False,
            show_surface=False,
        )),
        host,
    )

    assert host.attribute_calls == []
    assert payload.surface_attributes == {}
    assert payload.particle_attributes == {}
    assert payload.whitewater_attributes == {}


@pytest.mark.usefixtures("bpy_stub")
def test_cache_payload_uses_same_canonical_attribute_keys(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.io import cache as cache_io

    expected = np.array([3.0, 4.0], dtype=np.float32)
    monkeypatch.setattr(
        cache_io, "validate_optional_attributes", lambda _frame_data: {})
    monkeypatch.setattr(
        output_publication, "_cached_values",
        lambda mode, _positions, _velocities=None: (
            expected if mode == "SPEED" else None),
    )
    payload = output_publication.prepare_cache_payload(
        SimpleNamespace(fluidsim=_live_settings(
            show_particles=False,
            show_whitewater=False,
            surface_attribute_mode="SPEED",
        )),
        {
            "surface_verts": _LiveAttributeHost.surface_mesh[0],
            "surface_tris": _LiveAttributeHost.surface_mesh[1],
        },
    )

    assert set(payload.surface_attributes) == {"speed"}
    np.testing.assert_array_equal(payload.surface_attributes["speed"], expected)


def test_viewport_cache_and_export_share_one_frame(tmp_path, monkeypatch):
    import sys
    import types

    monkeypatch.setitem(sys.modules, "bpy", sys.modules.get("bpy", types.ModuleType("bpy")))
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.io import cache, export

    calls = {}
    solver = _solver(calls)
    solver.settings = SimpleNamespace(
        surface_enabled=True, voxel_size=.1, surface_resolution_mode=0,
        surface_resolution_multiplier=1., surface_update_cadence=1,
        surface_smooth_iterations=0)
    solver.surface = SimpleNamespace(metadata=lambda: {"voxel_size": .1})
    frames = {}
    solver.host_frame = lambda: frames.setdefault(solver.frame, HostFrame(solver))
    fs = SimpleNamespace(
        show_particles=True, particle_attribute_mode="SPEED",
        show_whitewater=False, whitewater_enabled=False,
        whitewater_attribute_mode="NONE", show_surface=True,
        surface_enabled=True, surface_attribute_mode="NONE")

    output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=fs), solver.host_frame())
    payload = cache._frame_payload(CacheFramePayload.capture(
        solver, settings_signature="test-settings"))
    export.export_frame(solver, str(tmp_path / "frame"))

    assert set(payload) == {
        "format_version", "scene_key", "settings_signature", "positions", "velocities", "whitewater",

        "surface_verts", "surface_tris", "frame", "voxel_size",
        "surface_voxel_size", "surface_resolution_multiplier",
        "surface_resolution_mode", "surface_update_cadence",
        "surface_smooth_iterations", "particle_age", "particle_life",
        "particle_temperature", "particle_viscosity", "particle_density",
        "particle_time_offset", "whitewater_velocities", "whitewater_age",
        "whitewater_life", "whitewater_required", "whitewater_available",
        "whitewater_admitted", "whitewater_dropped", "whitewater_policy",
        "whitewater_status", "whitewater_type", "attribute_schema_version",
        "attribute_inventory_json", "surface_attribute_transfer_method",
        "liquid_sdf_sparse", "liquid_sdf_leaf_coords", "liquid_sdf_voxel_size"}
    assert calls["positions"] == calls["velocities"] == calls["surface"] == 1
    for name in ("age", "life", "temperature", "viscosity", "density",
                 "time_offset", "whitewater", "whitewater_velocity",
                 "whitewater_age", "whitewater_life", "whitewater_type"):
        assert calls[name] == 1
    assert calls.get("unused", 0) == 0
    sys.modules.pop("fluidSim_warp_blender51.blender.output_publication", None)
    sys.modules.pop("mathutils.kdtree", None)


def test_live_update_acquires_one_host_frame_then_publishes_owned_payload(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    calls = []
    host = SimpleNamespace(
        should_publish_surface=lambda cadence: calls.append(
            ("cadence", cadence)) or True)
    solver = SimpleNamespace(
        host_frame=lambda: calls.append("host_frame") or host)
    scene = SimpleNamespace(fluidsim=split_settings(SimpleNamespace(
        live_surface_publish_cadence=3)))
    session = SimpleNamespace(active=True, solver=solver)
    payload = SimpleNamespace(deferred=frozenset())

    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)
    monkeypatch.setattr(
        output_publication, "_live_deferral_active", lambda _scene: False)
    existing_surface = SimpleNamespace(
        type="MESH", data=SimpleNamespace(vertices=[1]))
    monkeypatch.setattr(
        output_publication, "output_object",
        lambda *_args: existing_surface)
    monkeypatch.setattr(
        output_publication, "prepare_live_payload",
        lambda scene_arg, host_arg, publish_surface, *, defer_hidden: (
            calls.append(("live_prepare", scene_arg, host_arg, publish_surface,
                          defer_hidden))
            or payload))
    monkeypatch.setattr(
        output_publication, "publish_payload",
        lambda scene_arg, payload_arg, *, preserve_preview_points=False: calls.append(
            ("publish", scene_arg, payload_arg, preserve_preview_points)))

    output_publication.update_outputs(scene, session)

    assert calls == [
        "host_frame", ("cadence", 3),
        ("live_prepare", scene, host, True, False),
        ("publish", scene, payload, False),
    ]


def test_cache_update_prepares_cache_payload_without_live_readback(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    calls = []
    scene = object()
    frame_data = {"frame": 4}
    payload = object()
    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)
    monkeypatch.setattr(
        output_publication, "prepare_live_payload",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            AssertionError("cache publication entered live readback")))
    monkeypatch.setattr(
        output_publication, "prepare_cache_payload",
        lambda scene_arg, data_arg: calls.append(
            ("cache_prepare", scene_arg, data_arg)) or payload)
    monkeypatch.setattr(
        output_publication, "publish_payload",
        lambda scene_arg, payload_arg, *, preserve_preview_points=False: calls.append(
            ("publish", scene_arg, payload_arg, preserve_preview_points)))

    output_publication.update_outputs_from_cache_frame(scene, frame_data)

    assert calls == [
        ("cache_prepare", scene, frame_data),
        ("publish", scene, payload, True),
    ]


def test_render_input_sync_failure_returns_structured_warning(monkeypatch):
    import sys

    from fluidSim_warp_blender51.blender import output_publication

    failure = RuntimeError("render adapter unavailable")
    geometry_nodes = SimpleNamespace(
        sync_render_inputs=lambda _scene: (_ for _ in ()).throw(failure)
    )
    monkeypatch.setitem(
        sys.modules,
        "fluidSim_warp_blender51.blender.geometry_nodes",
        geometry_nodes,
    )

    result = output_publication._sync_render_inputs(object())

    assert result.synchronized is False
    assert result.phase == "RENDER_INPUT_SYNC"
    assert result.exception is failure
    assert result.warning == (
        "Render input synchronization failed: RuntimeError: "
        "render adapter unavailable"
    )


def test_publisher_only_path_poisons_actual_solver_warp_and_blender_entrypoints(
        monkeypatch):
    import warp as wp
    from fluidSim_warp_blender51.blender import output_publication
    from fluidSim_warp_blender51.sim import frame_output, solver, surface

    def forbidden(name):
        def fail(*_args, **_kwargs):
            raise AssertionError(f"publisher called forbidden entry point: {name}")
        return fail

    # Poison the real imported/module-global boundaries, not attributes added
    # to a duck-typed payload. A new publisher dependency fails at its source.
    for name in ("host_frame", "particle_positions", "particle_velocities",
                 "surface_mesh"):
        monkeypatch.setattr(solver.FluidSolver, name, forbidden(name))
    monkeypatch.setattr(frame_output.HostFrame, "__init__", forbidden("HostFrame"))
    monkeypatch.setattr(surface.SurfacePipeline, "mesh", forbidden("surface.mesh"))
    monkeypatch.setattr(
        surface.SurfaceExtractor, "extract", forbidden("surface.extract"))
    monkeypatch.setattr(wp.array, "numpy", forbidden("warp.array.numpy"))
    monkeypatch.setattr(wp, "synchronize", forbidden("warp.synchronize"))
    monkeypatch.setattr(
        wp, "synchronize_device", forbidden("warp.synchronize_device"))

    poisoned_ids = SimpleNamespace(
        new=forbidden("Blender ID creation"),
        remove=forbidden("Blender ID removal"), get=lambda _name: None)
    poisoned_links = SimpleNamespace(
        link=forbidden("Blender relation link"),
        unlink=forbidden("Blender relation unlink"))
    fake_bpy = SimpleNamespace(
        data=SimpleNamespace(
            collections=poisoned_ids, objects=poisoned_ids,
            meshes=poisoned_ids, pointclouds=poisoned_ids,
            materials=poisoned_ids),
        context=SimpleNamespace(
            evaluated_depsgraph_get=forbidden("depsgraph acquisition"),
            view_layer=SimpleNamespace(update=forbidden("depsgraph update"))),
        relation_entrypoints=poisoned_links,
    )
    monkeypatch.setattr(output_publication, "bpy", fake_bpy)
    monkeypatch.setattr(output_publication, "_require_bpy", lambda: fake_bpy)

    payload = output_publication.PublicationPayload(
        voxel_size=.1, publish_surface=True,
        surface_visible=False, surface_attribute_mode="NONE",
        surface_verts=np.zeros((0, 3), np.float32),
        surface_tris=np.zeros((0, 3), np.int32), surface_attributes={},
        particles_visible=False, particle_attribute_mode="NONE",
        particle_radius=.01, particles=np.zeros((0, 3), np.float32),
        particle_attributes={}, whitewater_visible=False,
        whitewater_output_mode="COMBINED",
        whitewater_attribute_mode="NONE", whitewater_radius=.01,
        whitewater=np.zeros((0, 3), np.float32), whitewater_attributes={})
    calls = []
    monkeypatch.setattr(
        output_publication, "output_object",
        lambda _scene, name: calls.append(("lookup", name)))
    monkeypatch.setattr(
        output_publication, "_clear_points",
        lambda _scene, name: calls.append(("clear", name)))
    for name in ("_swap_mesh", "_swap_points", "_swap_vertex_cloud",
                 "_replace_datablock", "_link_relation"):
        monkeypatch.setattr(output_publication, name, forbidden(name))

    output_publication.publish_payload(object(), payload)

    assert calls == [
        ("lookup", output_publication.SURFACE_NAME),
        ("clear", output_publication.PARTICLES_NAME),
        ("clear", output_publication.WHITEWATER_NAME),
        ("lookup", output_publication.WHITEWATER_NAME),
        ("clear", output_publication.FOAM_NAME),
        ("lookup", output_publication.FOAM_NAME),
        ("clear", output_publication.BUBBLES_NAME),
        ("lookup", output_publication.BUBBLES_NAME),
        ("clear", output_publication.SPRAY_NAME),
        ("lookup", output_publication.SPRAY_NAME),
    ]


def test_output_cost_counters_separate_all_four_phases(monkeypatch):
    import sys
    import types

    from fluidSim_warp_blender51 import blender
    from fluidSim_warp_blender51.blender import output_publication

    # This counter test creates no outputs. Keep Blender material imports
    # scoped to the test instead of relying on another test's bpy stub.
    materials = types.ModuleType("fluidSim_warp_blender51.blender.materials")
    monkeypatch.setitem(sys.modules, materials.__name__, materials)
    monkeypatch.setattr(blender, "materials", materials, raising=False)

    fs = SimpleNamespace(
        show_surface=False, surface_enabled=False, surface_attribute_mode="NONE",
        show_particles=False, particle_attribute_mode="NONE",
        show_whitewater=False, whitewater_enabled=False,
        whitewater_attribute_mode="NONE", voxel_size=.1)
    scene = SimpleNamespace(fluidsim=fs)
    host = SimpleNamespace(solver=SimpleNamespace(
        settings=SimpleNamespace(voxel_size=.1)))

    output_publication.output_cost_counts(reset=True)
    live = output_publication.prepare_live_payload(scene, host)
    cache = output_publication.prepare_cache_payload(scene, {})
    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)
    monkeypatch.setattr(output_publication, "output_object", lambda *_args: None)
    monkeypatch.setattr(output_publication, "_clear_points", lambda *_args: None)
    output_publication.prepare_outputs(scene)
    output_publication.publish_payload(scene, live)

    counts = output_publication.output_cost_counts()
    assert {phase: values["invocations"] for phase, values in counts.items()} == {
        "live_adaptation": 1,
        "cache_adaptation": 1,
        "output_preparation": 1,
        "output_publication": 1,
    }
    assert counts["live_adaptation"]["host_frame_acquisitions"] == 0
    assert counts["live_adaptation"]["device_readbacks"] == 0
    assert counts["cache_adaptation"]["device_readbacks"] == 0
    assert counts["output_preparation"]["blender_id_creations"] == 0
    assert counts["output_publication"]["blender_id_creations"] == 0
    assert cache.publish_surface is True


@pytest.mark.usefixtures("bpy_stub")
def test_playback_defers_hidden_render_only_outputs_without_readback():
    from fluidSim_warp_blender51.blender import output_publication

    class _NoSurfaceHost(_LiveAttributeHost):
        @property
        def surface_mesh(self):
            raise AssertionError("deferred surface must not be read back")

    host = _NoSurfaceHost()
    settings = split_settings(_live_settings(
        show_whitewater=False, liquid_preview_enabled=True))
    payload = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=settings), host, defer_hidden=True)

    assert payload.deferred == frozenset({
        output_publication.SURFACE_NAME, output_publication.PARTICLES_NAME})
    assert [kind for kind, _ in host.attribute_calls] == []
    # Liquid Preview still draws from the published positions.
    assert len(payload.particles) == 1

    eager = output_publication.prepare_live_payload(
        SimpleNamespace(fluidsim=settings), _LiveAttributeHost())
    assert eager.deferred == frozenset()
    assert len(eager.surface_verts) == 2


def test_update_outputs_tracks_and_catches_up_deferred_outputs(monkeypatch):
    from fluidSim_warp_blender51.blender import output_publication

    host = SimpleNamespace(should_publish_surface=lambda _cadence: True)
    solver = SimpleNamespace(host_frame=lambda: host)
    scene = SimpleNamespace(name="Scene", as_pointer=lambda: 123, fluidsim=split_settings(
        SimpleNamespace(live_surface_publish_cadence=1, cache_playback_enabled=False)))
    session = SimpleNamespace(
        active=True, solver=solver, owns_scene=lambda s: s.as_pointer() == 123)
    prepared = []
    failed = False

    def prepare(_scene, _host, publish_surface, *, defer_hidden):
        prepared.append((publish_surface, defer_hidden))
        return SimpleNamespace(deferred=frozenset(
            {output_publication.SURFACE_NAME} if defer_hidden else ()))

    monkeypatch.setattr(output_publication, "_require_bpy", lambda: None)
    monkeypatch.setattr(output_publication, "output_object", lambda *_a: None)
    monkeypatch.setattr(output_publication, "prepare_live_payload", prepare)
    def publish(*_args, **_kwargs):
        if failed:
            raise RuntimeError("second family write failed")

    monkeypatch.setattr(output_publication, "publish_payload", publish)
    monkeypatch.setattr(output_publication, "_live_deferral_active", lambda _s: True)
    monkeypatch.setattr(output_publication, "_DEFERRED_OUTPUTS", {})

    output_publication.update_outputs(scene, session)
    assert output_publication.has_deferred_outputs(scene)

    wrapped_scene = SimpleNamespace(**vars(scene))
    wrapped_scene.name = "Renamed"
    failed = True
    with pytest.raises(RuntimeError, match="second family"):
        output_publication.catch_up_deferred_outputs(wrapped_scene, session)
    assert output_publication.has_deferred_outputs(wrapped_scene)
    failed = False
    output_publication.catch_up_deferred_outputs(wrapped_scene, session)
    assert prepared == [(True, True), (True, False), (True, False)]
    assert not output_publication.has_deferred_outputs(scene)
    # Nothing pending: a second catch-up publishes nothing.
    output_publication.catch_up_deferred_outputs(scene, session)
    assert len(prepared) == 3
