"""Blender-owned authored-scene to running-solver admission transaction.

Admission performs every non-destructive gather, compile, memory, capacity and
integrity check against one :class:`AdmissionSnapshot` before Replacement
Cutover. Replacement candidates are staged while the current solver remains
authoritative, with their peak residency included in admission planning. Only
a failure after the authority swap leaves a clean, inactive Solver Session.
"""

from __future__ import annotations

import gc
import math
import traceback
from contextlib import contextmanager
from dataclasses import dataclass, replace
from types import SimpleNamespace

from ..sim import constants as C
from ..sim import narrow_band
from . import surface_backend
from .scene_access import active_domain_settings
from .scene_inputs import SceneInputs
from .solver_settings import build_settings, domain_transform


class ReplacementRetirementError(RuntimeError):
    """Authority transferred, but retiring the previous runtime failed.

    The candidate belongs to Session already; Admission must release through
    Session rather than discard it as an uncommitted candidate.
    """


def capacity_blocking_message(blockers):
    """Render bounded, actionable source-capacity blockers for UI/errors."""
    details = []
    labels = {
        "PARTICLE_CAPACITY": "particles",
        "LEAF_CAPACITY": "leaves",
        "MEMORY_ESTIMATE": "estimated bytes",
        "PARTICLE_DEMAND_UNKNOWN": "particle demand",
    }
    for blocker in blockers:
        code = str(getattr(blocker, "code", "CAPACITY"))
        label = labels.get(code, code.lower().replace("_", " "))
        required = getattr(blocker, "required", None)
        available = getattr(blocker, "available", None)
        if required is None:
            reason = str(getattr(blocker, "message", "") or "").strip()
            suffix = f": {reason}" if reason else ""
            details.append(
                f"{label} is unknown and cannot be admitted safely{suffix}")
        else:
            details.append(f"{label} required {required}, available {available}")
    joined = "; ".join(details) or "source capacity could not be admitted"
    return (
        f"FluidSim source capacity blocked: {joined}. "
        "No partial source emission was committed. Adjust settings or apply "
        "an explicit planner suggestion, then Initialize/Reset and retry."
    )


def narrow_band_refusal(settings, scene_objects):
    """The narrow-band admission refusal for ``settings`` in a scene, or "".

    Initialize/Reset refuse narrow-band particles with features that keep
    per-particle interior state. Edits that reach a running solver without a
    new admission (live settings, scene sync) ask the same question here.
    """
    if not bool(getattr(settings, "narrow_band_enabled", False)):
        return ""
    reasons = narrow_band.scene_blocking_reasons(settings, scene_objects or ())
    return narrow_band.refusal_message(reasons) if reasons else ""


def rigid_refusal(scene_objects):
    """The Dynamic collider admission refusal for a scene, or "".

    A Dynamic collider cannot also be (or carry) a source or sink, cannot be
    animated by the user, and a scene holds at most ``MAX_BODIES`` of them
    (docs/specs/4.0/SPEC-rigid-coupling.md).
    """
    from ..sim import rigid_scene

    reasons = rigid_scene.scene_blocking_reasons(scene_objects or ())
    return rigid_scene.refusal_message(reasons) if reasons else ""


def reset_memory_blocking_message(capacity_plan):
    estimate = int(getattr(capacity_plan, "estimated_bytes", 0))
    budget = int(getattr(capacity_plan, "budget_bytes", 0))
    return (
        "Reset replacement cannot be prepared while the live solver remains "
        f"authoritative (old-solver + candidate estimate {estimate / 1024**3:.1f} "
        f"GiB, safe budget {budget / 1024**3:.1f} GiB). The live solver was "
        "preserved; review capacity options or Reinitialize explicitly."
    )


def _begin_rigid_run(scene):
    """A new run clears published Dynamic collider poses (Reset contract)."""
    if not hasattr(scene, "objects"):
        return
    from . import rigid_publication

    rigid_publication.begin_run(scene)


def _pointer(value):
    as_pointer = getattr(value, "as_pointer", None)
    return int(as_pointer()) if callable(as_pointer) else id(value)


def _depsgraph_generation(depsgraph):
    if depsgraph is None:
        return None
    updates = []
    for update in getattr(depsgraph, "updates", ()) or ():
        updated = getattr(update, "id", None)
        updated = getattr(updated, "original", updated)
        if updated is not None:
            updates.append(_pointer(updated))
    return (_pointer(depsgraph), tuple(sorted(updates)))


def _authoritative_depsgraph(depsgraph):
    """Acquire exactly one evaluated dependency graph for this admission."""
    if depsgraph is not None:
        return depsgraph
    import bpy

    return bpy.context.evaluated_depsgraph_get()


@dataclass
class AdmissionSnapshot:
    """One owned capture used by an entire Simulation Admission attempt."""

    scene_identity: object
    scene_key: str
    frame: int
    frame_start: int
    depsgraph_generation: object
    configured_device: str
    domain_transform: object
    domain_min: tuple
    domain_max: tuple
    settings: object
    profiling_enabled: bool
    profiling_sync: bool
    scene_inputs: SceneInputs | None
    descriptors: tuple
    extra_plans: tuple
    colliders: tuple
    force_fields: tuple
    height_source: object
    seeds: tuple
    footprints: tuple
    collider_footprints: tuple
    resources: object
    capacity_plan: object
    effects: tuple = ()
    depsgraph: object = None

    def assert_evaluation_valid(self, scene):
        if int(getattr(scene, "frame_current", self.frame)) != self.frame:
            raise RuntimeError(
                "FluidSim admission snapshot invalidated while gathering scene")
        if _depsgraph_generation(self.depsgraph) != self.depsgraph_generation:
            raise RuntimeError(
                "FluidSim admission depsgraph generation invalidated while "
                "gathering scene")

    def release_transients(self):
        inputs, self.scene_inputs = self.scene_inputs, None
        if inputs is not None:
            inputs.clear()

    def transfer_scene_inputs(self):
        inputs, self.scene_inputs = self.scene_inputs, None
        return inputs


# The allocation the running solver was admitted with. These are the solver
# settings that reinitialize-class edits (voxel size / divisions / Quality,
# domain object and bounds, leaf and whitewater storage, device) feed; a Reset
# keeps them so a pending "Reinitialize" stays true. The particle pool is
# carried separately as the runtime capacity.
RESET_PRESERVED_ALLOCATION_FIELDS = (
    "device", "voxel_size", "domain_min", "domain_max", "leaf_capacity",
    "max_whitewater",
)


def _integrity_blockers(capacity_plan):
    return tuple(blocker for blocker in capacity_plan.blockers
                 if blocker.code != "MEMORY_ESTIMATE")


def _plan_capacity(
        settings, footprints, seeds, collider_footprints, resources, *,
        additional_transaction_bytes=0):
    from ..sim.capacity_service import PreparedCapacityInput, assess

    prepared = PreparedCapacityInput(
        tuple(footprints), tuple(seeds), tuple(collider_footprints))
    return assess(
        settings, prepared, resources,
        additional_transaction_bytes=additional_transaction_bytes,
    ).plan


def _legacy_footprint(legacy_plan, compiler, context, settings):
    from ..sim.capacity_planner import DemandQuality, leaf_coords_for_world_bounds
    from ..sim.enums import SourceOperation

    legacy_batch = compiler.compile((legacy_plan,), context)
    compiled = legacy_batch.footprints[0]
    if compiled.particle_quality is not DemandQuality.UNKNOWN:
        return compiled
    bounds = getattr(legacy_plan.region, "bounds", None)
    coords = (leaf_coords_for_world_bounds(settings, *bounds())
              if bounds is not None else ())
    if legacy_plan.operation == SourceOperation.LIQUID:
        target = max(0, min(C.MAX_PARTICLES_PER_VOXEL, int(math.ceil(
            float(legacy_plan.payload.target_particles_per_voxel)))))
        particle_demand = len(coords) * 512 * target
        quality = DemandQuality.UPPER_BOUND
    else:
        particle_demand = 0
        quality = DemandQuality.EXACT
    return SimpleNamespace(
        stable_id=str(legacy_plan.stable_id),
        particle_demand=particle_demand,
        particle_quality=quality,
        leaf_coords=coords,
        staging_bytes=0,
        reason="legacy device predicate bounded by clipped AABB leaves",
    )


def capture_snapshot(
        scene, settings, resources, *, depsgraph=None, scene_identity=None,
        scene_key="", effect_builder=lambda _scene: (),
        additional_transaction_bytes=0, frozen_input_state=None,
        collider_history=None):
    """Gather and compile one evaluated scene exactly once.

    The compiler is always released.  The returned SceneInputs owner is either
    transferred to the running session or cleared by the caller on every exit.
    """
    from ..sim.capacity_planner import DemandQuality, leaf_coords_for_world_bounds
    from ..sim.enums import SourceOperation
    from ..sim.source_compat import descriptors_to_plans, height_descriptor_to_plan
    from ..sim.source_regions import CompileContext, SourceCompiler

    depsgraph = _authoritative_depsgraph(depsgraph)
    generation = _depsgraph_generation(depsgraph)
    frame = int(getattr(scene, "frame_current", 0))
    captured_domain_transform = domain_transform(scene)
    inputs = SceneInputs()
    compiler = SourceCompiler()
    try:
        if frozen_input_state is not None:
            inputs.restore_frozen_state(frozen_input_state)
        if collider_history is not None:
            inputs.restore_collider_history(collider_history)
        evaluation = inputs.evaluate(
            scene, depsgraph, device=settings.device, staged=True,
            include_auto_seeds=True)
        descriptors = evaluation.descriptors
        extra_plans = evaluation.source_plans
        colliders = evaluation.colliders
        force_fields = evaluation.force_fields
        height_source = evaluation.height_source
        seeds = evaluation.seeds
        effects = tuple(effect_builder(scene))

        legacy_plans = tuple(descriptors_to_plans(
            descriptors, session_generation=evaluation.session_generation))
        plans = list(extra_plans)
        if getattr(height_source, "enabled", False):
            height_plan = height_descriptor_to_plan(
                height_source, session_generation=evaluation.session_generation)
            if not getattr(height_source, "emit_particles", False):
                height_plan = replace(
                    height_plan, operation=SourceOperation.ACTIVATION)
            plans.append(height_plan)

        context = CompileContext(
            frame=frame, substep=0,
            session_generation=evaluation.session_generation,
            device="cpu",
            origin=tuple(float(value) for value in settings.domain_min),
            voxel_size=float(settings.voxel_size),
            domain_min=tuple(float(value) for value in settings.domain_min),
            domain_max=tuple(float(value) for value in settings.domain_max),
            leaf_capacity=int(settings.leaf_capacity),
            particle_capacity=int(settings.max_particles), upload=False,
        )
        batch = compiler.compile(tuple(plans), context)
        footprints = [
            _legacy_footprint(plan, compiler, context, settings)
            for plan in legacy_plans
        ]
        footprints.extend(batch.footprints)
        batch_errors = tuple(
            item for item in batch.diagnostics
            if item.severity == "ERROR"
            and item.code not in {"SOURCE_LEAF_CAPACITY"}
            and not any(item in source.region.diagnostics
                        for source in batch.sources))
        if batch_errors:
            footprints.append(SimpleNamespace(
                stable_id="source-batch", particle_demand=None,
                particle_quality=DemandQuality.UNKNOWN, leaf_coords=(),
                staging_bytes=0,
                reason="; ".join(item.message for item in batch_errors),
            ))

        collider_footprints = tuple(SimpleNamespace(
            leaf_coords=leaf_coords_for_world_bounds(
                settings, collider.aabb_min, collider.aabb_max))
            for collider in colliders)
        capacity_plan = _plan_capacity(
            settings, tuple(footprints), seeds, collider_footprints, resources,
            additional_transaction_bytes=additional_transaction_bytes)
        fs = active_domain_settings(scene)
        snapshot = AdmissionSnapshot(
            scene_identity=scene_identity,
            scene_key=str(scene_key),
            frame=frame,
            frame_start=int(getattr(scene, "frame_start", 1)),
            depsgraph_generation=generation,
            configured_device=str(settings.device),
            domain_transform=captured_domain_transform,
            domain_min=tuple(float(value) for value in settings.domain_min),
            domain_max=tuple(float(value) for value in settings.domain_max),
            settings=settings,
            profiling_enabled=bool(getattr(fs, "profiling_enabled", False)),
            profiling_sync=bool(getattr(fs, "profiling_sync", False)),
            scene_inputs=inputs,
            descriptors=descriptors,
            extra_plans=extra_plans,
            colliders=colliders,
            force_fields=force_fields,
            height_source=height_source,
            seeds=seeds,
            effects=effects,
            footprints=tuple(footprints),
            collider_footprints=collider_footprints,
            resources=resources,
            capacity_plan=capacity_plan,
            depsgraph=depsgraph,
        )
        snapshot.assert_evaluation_valid(scene)
        return snapshot
    except Exception:
        inputs.clear()
        raise
    finally:
        compiler.release()


def replan_snapshot(
        snapshot, settings, *, resources=None, additional_transaction_bytes=0):
    """Reassess capacity from the original snapshot without a second gather.

    Returns a new snapshot that shares the original's gathered inputs; the
    original is left untouched so a rejected candidate can fall back to it.
    """
    resources = snapshot.resources if resources is None else resources
    return replace(
        snapshot,
        settings=settings,
        configured_device=str(settings.device),
        resources=resources,
        capacity_plan=_plan_capacity(
            settings, snapshot.footprints, snapshot.seeds,
            snapshot.collider_footprints, resources,
            additional_transaction_bytes=additional_transaction_bytes),
    )


def discard_prepared_solver(solver):
    """Release only an uncommitted candidate, never the live session."""
    if solver is None:
        return
    device = getattr(solver, "device", None)
    release = getattr(solver, "release", None)
    if callable(release):
        release()
    from ..sim.memory_safety import release_cuda_memory
    release_cuda_memory(device)


class SimulationAdmission:
    """Deep admission owner used by one Solver Session."""

    def __init__(self, session, *, scene_identity,
                 applied_state_capture, reset_settings_apply,
                 effect_builder=None, effect_publisher=None):
        self.session = session
        self._scene_identity = scene_identity
        self._effect_builder = effect_builder or (lambda _scene: ())
        self._effect_publisher = effect_publisher
        self._capture_applied_state = applied_state_capture
        self._apply_reset_settings = reset_settings_apply

    def _plan_scene(
            self, scene, settings, resources, *, depsgraph=None,
            additional_transaction_bytes=0, frozen_input_state=None,
            collider_history=None):
        from . import cache_identity

        return capture_snapshot(
            scene, settings, resources, depsgraph=depsgraph,
            scene_identity=self._scene_identity(scene),
            scene_key=cache_identity.scene_key(scene),
            effect_builder=self._effect_builder,
            additional_transaction_bytes=additional_transaction_bytes,
            **({"frozen_input_state": frozen_input_state}
               if frozen_input_state is not None else {}),
            **({"collider_history": collider_history}
               if collider_history is not None else {}),
        )

    def _replan_snapshot(
            self, snapshot, settings, resources, *, scene=None,
            depsgraph=None, additional_transaction_bytes=0):
        if not hasattr(snapshot, "footprints"):
            if scene is None:
                return snapshot
            return self._plan_scene(
                scene, settings, resources, depsgraph=depsgraph,
                additional_transaction_bytes=additional_transaction_bytes)
        return replan_snapshot(
            snapshot, settings, resources=resources,
            additional_transaction_bytes=additional_transaction_bytes)

    def _owns_scene(self, scene):
        owns = getattr(self.session, "owns_scene", None)
        if callable(owns):
            return bool(owns(scene))
        return getattr(self.session, "solver", None) is not None

    def _live_solver_bytes(self):
        if getattr(self.session, "solver", None) is None:
            return 0
        from ..sim.memory_safety import estimate_solver_bytes
        return estimate_solver_bytes(self.session.solver.settings)

    def _preflight(self, scene, *, depsgraph=None, runtime_capacity=None,
                   ignore_memory_safeguard=False,
                   defer_particle_growth=False, operation=None,
                   applied_allocation=None, frozen_input_state=None,
                   collider_history=None, exact_settings=None,
                   minimum_leaf_capacity=None):
        from ..sim.memory_safety import vram_snapshot

        if operation is None:
            operation = (
                "REINITIALIZE" if self._owns_scene(scene)
                else "INITIALIZE")
        if exact_settings is not None:
            # Replacing a running solver in place: admit, plan and allocate
            # exactly the settings it runs with, not the scene's edits.
            settings = exact_settings
        else:
            settings = build_settings(scene)
        if minimum_leaf_capacity is not None and (
                int(settings.leaf_capacity) < int(minimum_leaf_capacity)):
            # A saved checkpoint holds more leaves than the authored value;
            # the authored setting is left alone, only the allocation grows.
            settings = replace(
                settings, leaf_capacity=int(minimum_leaf_capacity))
        if applied_allocation is not None and exact_settings is None:
            preserved = {
                name: getattr(applied_allocation, name)
                for name in RESET_PRESERVED_ALLOCATION_FIELDS
                if hasattr(applied_allocation, name) and hasattr(settings, name)}
            if preserved:
                settings = replace(settings, **preserved)
        refusal = (
            narrow_band_refusal(settings, getattr(scene, "objects", ()))
            or rigid_refusal(getattr(scene, "objects", ())))
        if refusal:
            raise RuntimeError(refusal)
        if runtime_capacity is not None:
            settings = replace(settings, max_particles=int(runtime_capacity))
        resources = vram_snapshot(settings.device)
        live_solver_bytes = self._live_solver_bytes()
        snapshot = self._plan_scene(
            scene, settings, resources, depsgraph=depsgraph,
            additional_transaction_bytes=live_solver_bytes,
            **({"frozen_input_state": frozen_input_state}
               if frozen_input_state is not None else {}),
            **({"collider_history": collider_history}
               if collider_history is not None else {}))
        snapshot.settings = settings
        if not hasattr(snapshot, "frame_start"):
            snapshot.frame_start = int(getattr(scene, "frame_start", 1))
        try:
            initial_growth = None
            blocker = next((
                item for item in snapshot.capacity_plan.blockers
                if item.code == "PARTICLE_CAPACITY" and item.required is not None
            ), None)
            if (blocker is not None
                    and bool(getattr(settings, "auto_grow_particles", True))):
                from ..sim.particle_capacity import growth_target

                original_snapshot = snapshot
                target = growth_target(
                    int(settings.max_particles), int(blocker.required))
                candidate_settings = replace(settings, max_particles=target)
                candidate_snapshot = self._replan_snapshot(
                    snapshot, candidate_settings, resources, scene=scene,
                    depsgraph=depsgraph,
                    additional_transaction_bytes=live_solver_bytes)
                candidate_integrity = _integrity_blockers(
                    candidate_snapshot.capacity_plan)
                candidate_memory = any(
                    item.code == "MEMORY_ESTIMATE"
                    for item in candidate_snapshot.capacity_plan.blockers)
                if (not candidate_integrity
                        and (not candidate_memory or ignore_memory_safeguard)):
                    initial_growth = (int(settings.max_particles), int(target))
                    settings = candidate_settings
                    snapshot = candidate_snapshot
                else:
                    snapshot = original_snapshot
            self.session.set_capacity_plan(
                scene, snapshot.capacity_plan, operation=operation,
                memory_bypassed=ignore_memory_safeguard)
            integrity = _integrity_blockers(snapshot.capacity_plan)
            if defer_particle_growth:
                integrity = tuple(
                    item for item in integrity
                    if not (item.code == "PARTICLE_CAPACITY"
                            and item.required is not None))
            if integrity:
                raise RuntimeError(capacity_blocking_message(integrity))
            memory_blockers = tuple(
                item for item in snapshot.capacity_plan.blockers
                if item.code == "MEMORY_ESTIMATE")
            if memory_blockers and not ignore_memory_safeguard:
                if operation == "RESET":
                    raise RuntimeError(reset_memory_blocking_message(
                        snapshot.capacity_plan))
                estimate = int(snapshot.capacity_plan.estimated_bytes)
                budget = int(snapshot.capacity_plan.budget_bytes)
                raise RuntimeError(
                    "FluidSim memory safeguard stopped initialization before CUDA "
                    f"allocation (estimated {estimate / 1024**3:.1f} GiB, safe live "
                    f"budget {budget / 1024**3:.1f} GiB). Review Capacity Options, "
                    "then retry. This estimate is not an OOM guarantee.")

            resources = vram_snapshot(settings.device)
            from ..sim.capacity_planner import CapacityPlan
            from ..sim.capacity_service import refresh_resources
            if isinstance(snapshot.capacity_plan, CapacityPlan):
                snapshot.resources = resources
                snapshot.capacity_plan = refresh_resources(
                    snapshot.capacity_plan, settings, resources)
            else:
                snapshot = self._replan_snapshot(
                    snapshot, settings, resources, scene=scene,
                    depsgraph=depsgraph,
                    additional_transaction_bytes=live_solver_bytes)
            snapshot.settings = settings
            if not hasattr(snapshot, "frame_start"):
                snapshot.frame_start = int(getattr(scene, "frame_start", 1))
            self.session.set_capacity_plan(
                scene, snapshot.capacity_plan, operation=operation,
                memory_bypassed=ignore_memory_safeguard)
            late_integrity = _integrity_blockers(snapshot.capacity_plan)
            late_memory = tuple(
                item for item in snapshot.capacity_plan.blockers
                if item.code == "MEMORY_ESTIMATE")
            if late_integrity:
                raise RuntimeError(capacity_blocking_message(late_integrity))
            if late_memory and not ignore_memory_safeguard:
                if operation == "RESET":
                    raise RuntimeError(reset_memory_blocking_message(
                        snapshot.capacity_plan))
                raise RuntimeError(capacity_blocking_message(late_memory))
            return snapshot, initial_growth
        except Exception:
            self._release_snapshot(snapshot)
            raise

    def refresh_capacity_plan(self, scene, depsgraph=None, *, operation=None):
        if operation is None:
            owned = self.session.capacity_plan_for_scene(scene)
            operation = (
                self.session.capacity_plan_operation if owned is not None
                else ("REINITIALIZE" if self._owns_scene(scene)
                      else "INITIALIZE"))
        settings = build_settings(scene)
        if operation == "RESET" and self._owns_scene(scene):
            settings = replace(
                settings,
                max_particles=int(self.session.solver.particles.capacity))
        from ..sim.memory_safety import vram_snapshot
        resources = vram_snapshot(settings.device)
        snapshot = self._plan_scene(
            scene, settings, resources, depsgraph=depsgraph,
            additional_transaction_bytes=self._live_solver_bytes())
        try:
            return self.session.set_capacity_plan(
                scene, snapshot.capacity_plan, operation=operation)
        finally:
            self._release_snapshot(snapshot)

    def _allocate_solver(self, snapshot, profiler):
        from ..sim.solver import FluidSolver

        return FluidSolver(snapshot.settings, profiler=profiler)

    def _configure_candidate(self, candidate, snapshot, scene):
        inputs = snapshot.scene_inputs
        # Staging ends here: build real meshes even on a CPU solver device.
        inputs.materialize_device_meshes(
            snapshot.descriptors, snapshot.colliders,
            snapshot.configured_device)
        candidate.set_source_batch(snapshot.descriptors, snapshot.extra_plans)
        candidate.set_colliders(snapshot.colliders)
        candidate.set_force_fields(snapshot.force_fields)
        candidate.set_height_source(snapshot.height_source)

        from ..sim.effects.compiler import build_candidate_effects
        from .effects import trust_store_for_scene

        effect_candidate = build_candidate_effects(
            snapshot.effects,
            device=snapshot.configured_device,
            trust_store=trust_store_for_scene(scene),
        )
        if not effect_candidate.success:
            issue = effect_candidate.issues[0] if effect_candidate.issues else None
            message = issue.message if issue is not None else "effect candidate validation failed"
            raise RuntimeError(f"Custom Effects admission failed closed: {message}")
        if not candidate.set_custom_effect_candidate(effect_candidate):
            raise RuntimeError("Custom Effects candidate could not be installed atomically")
        return ()

    def _prepare_solver_replacement(self, scene, settings, snapshot, profiler):
        from . import sources

        candidate = None
        try:
            candidate = self._allocate_solver(snapshot, profiler)
            errors = self._configure_candidate(candidate, snapshot, scene)
            sources.commit_prepared_seeds(
                SimpleNamespace(solver=candidate), snapshot.seeds)
            result = getattr(
                getattr(candidate, "sourcing", None),
                "last_apply_result", {},
            )
            if result and not result.get("admitted", True):
                raise RuntimeError(capacity_blocking_message((SimpleNamespace(
                    code="PARTICLE_CAPACITY",
                    required=result.get("required"),
                    available=result.get("available"),
                ),)))
            return candidate, errors
        except Exception:
            if candidate is not None:
                discard_prepared_solver(candidate)
            else:
                from ..sim.memory_safety import release_cuda_memory
                release_cuda_memory(settings.device)
            raise

    def _commit_solver_replacement(
            self, candidate, snapshot, *, profiler, settings, solved_timeline_frame):
        transfer = getattr(snapshot, "transfer_scene_inputs", None)
        new_inputs = (
            transfer() if callable(transfer)
            else getattr(snapshot, "scene_inputs", self.session.scene_inputs))
        self.session.install_solver(
            candidate, profiler=profiler, device=settings.device,
            scene_inputs=new_inputs, admitted_effects=getattr(snapshot, "effects", ()),
            solved_timeline_frame=solved_timeline_frame)

    def _prepare_outputs(self, scene):
        from . import output_publication

        output_publication.prepare_outputs(scene)

    def _validate_effect_snapshot(self, scene, snapshot):
        if self._effect_publisher is not None:
            if tuple(self._effect_builder(scene)) != snapshot.effects:
                raise RuntimeError("Custom Effects changed during admission; retry preview")

    def _publish_effect_snapshot(self, scene, snapshot):
        if self._effect_publisher is not None:
            self._effect_publisher(scene, snapshot.effects)

    @staticmethod
    def _release_snapshot(snapshot):
        release = getattr(snapshot, "release_transients", None)
        if callable(release):
            release()
            return
        inputs = getattr(snapshot, "scene_inputs", None)
        clear = getattr(inputs, "clear", None)
        if callable(clear):
            clear()

    def _release_failed_cutover(self, scene, error):
        # Binding may still identify the previous scene. Global release is
        # intentional here: the replacement already owns this Session.
        try:
            self.session.force_release(scene=scene, preserve_error=True)
        except Exception as cleanup_error:
            detail = f"Replacement cleanup also failed: {cleanup_error!r}"
            error.add_note(detail)
            self.session.set_error(scene, f"{error!r}; {detail}")
            scene.fluidsim.status = (
                "Replacement failed after cutover; solver inactive, cleanup incomplete")
        else:
            scene.fluidsim.status = "Replacement failed after cutover; solver released"

    @contextmanager
    def _scene_surface_backend(self, scene):
        """The mesh a scene asks for applies while its solver is admitted.

        A refused admission keeps the previous solver, so it keeps that solver's
        mesh request as well.
        """
        saved = surface_backend.snapshot()
        surface_backend.apply_for_scene(scene)
        try:
            yield
        except BaseException:
            surface_backend.restore(saved)
            raise

    def initialize(self, scene, **kwargs):
        with self._scene_surface_backend(scene):
            return self._initialize(scene, **kwargs)

    def _initialize(self, scene, *, depsgraph=None, ignore_memory_safeguard=False,
                    frozen_input_state=None, minimum_leaf_capacity=None):
        from ..diagnostics.profiler import Profiler
        from . import cache_identity

        candidate = None
        replacement_committed = False
        snapshot = None
        try:
            operation = (
                "REINITIALIZE" if self._owns_scene(scene)
                else "INITIALIZE")
            snapshot, initial_growth = self._preflight(
                scene, depsgraph=depsgraph, operation=operation,
                ignore_memory_safeguard=ignore_memory_safeguard,
                **({"frozen_input_state": frozen_input_state}
                   if frozen_input_state is not None else {}),
                **({"minimum_leaf_capacity": minimum_leaf_capacity}
                   if minimum_leaf_capacity is not None else {}))
            validate = getattr(snapshot, "assert_evaluation_valid", None)
            if callable(validate):
                validate(scene)
            settings = snapshot.settings
            profiler = None
            if bool(getattr(snapshot, "profiling_enabled", False)):
                profiler = Profiler(
                    device=settings.device,
                    sync=bool(getattr(snapshot, "profiling_sync", False)))
            candidate, _configuration_warnings = self._prepare_solver_replacement(
                scene, settings, snapshot, profiler)
            self._validate_effect_snapshot(scene, snapshot)

            # Replacement Cutover: the candidate has passed admission. This is
            # the single authority swap; all candidate failures above preserve
            # the previously authoritative solver.
            self._commit_solver_replacement(
                candidate, snapshot, profiler=profiler, settings=settings,
                solved_timeline_frame=getattr(snapshot, "frame", getattr(scene, "frame_current", None)))
            replacement_committed = True
            candidate = None
            identity = getattr(snapshot, "scene_identity", None)
            if identity is None:
                identity = self._scene_identity(scene)
            key = getattr(snapshot, "scene_key", None)
            if key is None:
                key = cache_identity.scene_key(scene)
            self.session.bind_scene(identity, key)
            self.session.begin_run(
                int(getattr(
                    snapshot, "frame_start", getattr(scene, "frame_start", 1))),
                reported_growth_capacity=(
                    None if initial_growth is None else initial_growth[1]))
            _begin_rigid_run(scene)
            self._prepare_outputs(scene)
            fs = scene.fluidsim
            if initial_growth is not None:
                fs.status = (
                    "Solver ready — particle capacity grew "
                    f"{initial_growth[0]:,} → {initial_growth[1]:,}")
            else:
                fs.status = "Solver ready"
            self.session.clear_error(scene)
            self._capture_applied_state(scene, self.session)
            self._publish_effect_snapshot(scene, snapshot)
            return self.session
        except Exception as exc:
            self.session.set_error(scene, repr(exc))
            traceback.clear_frames(exc.__traceback__)
            # Constructor failures can strand self-referential candidate
            # objects in cleared traceback cycles before Session ownership is
            # established. Collect them before returning the failure.
            gc.collect()
            if isinstance(exc, ReplacementRetirementError):
                candidate = None
                self._release_failed_cutover(scene, exc)
            elif replacement_committed:
                self.session.release(scene, preserve_error=True)
            elif candidate is not None:
                discard_prepared_solver(candidate)
            raise
        finally:
            if snapshot is not None:
                self._release_snapshot(snapshot)

    @staticmethod
    def _running_effects(solver):
        """The effect stack the running solver executes, exactly as installed.

        The runtime manager is the authority: Compile & Apply swaps a new stack
        into it without touching the admission-time inventory, so that
        inventory can name effects that are no longer running (or miss new
        ones).
        """
        manager = getattr(getattr(solver, "features", None), "effects", None)
        applied_of = getattr(manager, "applied_instances", None)
        return tuple(applied_of()) if callable(applied_of) else ()

    def grow_leaf_capacity(self, scene, error, *, depsgraph=None,
                           effect_frame=None):
        """Replace the solver with one holding more sparse leaves, same state.

        Every per-voxel array is sized from the leaf capacity at allocation, so
        growth is a Replacement Cutover: a candidate solver is allocated with the
        larger capacity, configured from the scene, and handed the live solver's
        checkpoint state, all while the live solver stays authoritative. Only
        then does the Session swap. Any refusal or failure before the swap
        leaves the running simulation exactly as it was and is reported in the
        returned result; the frame cursor, cache coverage and authored settings
        are untouched (like particle growth, the authored value is not
        rewritten).
        """
        from ..sim.leaf_capacity import LeafGrowthResult, leaf_growth_target

        solver = getattr(self.session, "solver", None)
        required = int(error.required)
        current = int(error.capacity)
        if solver is None or not self._owns_scene(scene):
            return LeafGrowthResult(
                "BLOCKED", current, current, required,
                "no running solver owns this scene")
        if not bool(getattr(solver.settings, "auto_grow_particles", True)):
            return LeafGrowthResult(
                "DISABLED", current, current, required,
                "automatic capacity growth is turned off "
                "(Auto Grow Particle Pool)")
        if getattr(error, "substep_index", None) != 0:
            return LeafGrowthResult(
                "BLOCKED", current, current, required,
                "the frame had already started, so it cannot be repeated safely")
        total_cells = int(solver.grid.num_leaf_cells)
        target = leaf_growth_target(
            current, required, total_cells=total_cells)
        if target < required:
            return LeafGrowthResult(
                "BLOCKED", current, current, required,
                f"the domain holds only {total_cells:,} leaves"
                if total_cells < required
                else "the leaf growth limit was reached")
        if target <= current:
            return LeafGrowthResult(
                "SUFFICIENT", current, current, required)

        candidate = None
        snapshot = None
        committed = False
        try:
            # The checkpoint is the exact state the refused frame started from.
            state = solver.export_checkpoint_state()
            # Growth changes allocation only: the running solver's own settings
            # carry over whole, so pending Reset edits are not applied and an
            # Applied Settings Snapshot stays true.
            settings = replace(
                solver.settings, leaf_capacity=int(target),
                max_particles=int(solver.particles.capacity))
            # Inputs frozen at the first frame stay frozen in the replacement.
            frozen_state = self.session.scene_inputs.export_frozen_state()
            # Moving colliders get the velocity the refused frame was given.
            collider_history = self.session.scene_inputs.export_collider_history(
                int(getattr(scene, "frame_current", 0)))
            try:
                snapshot, _growth = self._preflight(
                    scene, depsgraph=depsgraph,
                    runtime_capacity=int(solver.particles.capacity),
                    operation="RESET", exact_settings=settings,
                    **({"frozen_input_state": frozen_state}
                       if frozen_state is not None else {}),
                    collider_history=collider_history)
            except RuntimeError as exc:
                return LeafGrowthResult(
                    "BLOCKED", current, current, required, str(exc))
            # The running effect stack carries over as applied, not the
            # scene's current (possibly unapplied or held) effect edits.
            snapshot.effects = self._running_effects(solver)
            # The new solver reads FLUIDSIM_SURFACE_BACKEND when it is built.
            # Initialize and reset already apply the scene's request; growth
            # is the same cutover and must too, or a cleared variable builds
            # the default mesh under a scene that asked for another.
            with self._scene_surface_backend(scene):
                candidate, _warnings = self._prepare_solver_replacement(
                    scene, settings, snapshot, self.session.profiler)
                candidate.import_checkpoint_state(state)
                effects = getattr(getattr(candidate, "features", None),
                                  "effects", None)
                if effects is not None:
                    if effect_frame is not None:
                        effects.mark_initialized_through(int(effect_frame) - 1)
                    old_effects = getattr(
                        getattr(solver, "features", None), "effects", None)
                    if old_effects is not None:
                        effects.adopt_cadence_history(old_effects)
                resume = getattr(candidate, "resume_refused_frame", None)
                if callable(resume):
                    # The refused frame's before-emission effects already ran and
                    # are part of the checkpoint.
                    resume()
                self._commit_solver_replacement(
                    candidate, snapshot, profiler=self.session.profiler,
                    settings=settings,
                    solved_timeline_frame=self.session.solved_timeline_frame)
                committed = True
                candidate = None
        except ReplacementRetirementError as exc:
            candidate = None
            self.session.set_error(scene, repr(exc))
            self._release_failed_cutover(scene, exc)
            raise
        except Exception as exc:  # noqa: BLE001 - every refusal keeps the live solver
            if committed:
                self.session.set_error(scene, repr(exc))
                self.session.release(scene, preserve_error=True)
                raise
            return LeafGrowthResult(
                "FAILED", current, current, required,
                f"leaf growth failed before the swap: {exc}")
        finally:
            if candidate is not None:
                discard_prepared_solver(candidate)
            if snapshot is not None:
                self._release_snapshot(snapshot)
        return LeafGrowthResult("GROWN", current, int(target), required)

    def reset(self, scene, *, depsgraph=None):
        if not self._owns_scene(scene):
            return
        with self._scene_surface_backend(scene):
            return self._reset(scene, depsgraph=depsgraph)

    def _reset(self, scene, *, depsgraph=None):
        runtime_capacity = int(self.session.solver.particles.capacity)
        candidate = None
        replacement_committed = False
        snapshot = None
        try:
            snapshot, replacement_growth = self._preflight(
                scene, depsgraph=depsgraph,
                runtime_capacity=runtime_capacity, operation="RESET",
                applied_allocation=getattr(
                    self.session.solver, "settings", None))
            settings = snapshot.settings
            candidate, _configuration_warnings = self._prepare_solver_replacement(
                scene, settings, snapshot, self.session.profiler)
            self._validate_effect_snapshot(scene, snapshot)
            self._commit_solver_replacement(
                candidate, snapshot, profiler=self.session.profiler, settings=settings,
                solved_timeline_frame=getattr(snapshot, "frame", getattr(scene, "frame_current", None)))
            replacement_committed = True
            candidate = None
            self.session.begin_run(
                int(getattr(
                    snapshot, "frame_start", getattr(scene, "frame_start", 1))),
                reported_growth_capacity=(
                    None if replacement_growth is None
                    else replacement_growth[1]))
            self.session.clear_error(scene)
            _begin_rigid_run(scene)
            from . import output_publication

            publication = output_publication.update_outputs(scene, self.session)
            self._capture_applied_state(scene, self.session, reset_only=True)
            self._publish_effect_snapshot(scene, snapshot)
            if replacement_growth is None:
                scene.fluidsim.status = "Simulation reset"
            else:
                scene.fluidsim.status = (
                    "Simulation reset — particle capacity grew "
                    f"{replacement_growth[0]:,} → {replacement_growth[1]:,}")
            # Reported like a live step's publication warning (Session.step).
            warning = str(getattr(publication, "warning", "") or "")
            if warning:
                self.session.set_error(scene, warning)
                scene.fluidsim.status = f"{scene.fluidsim.status} — {warning}"

        except Exception as exc:
            self.session.set_error(scene, repr(exc))
            traceback.clear_frames(exc.__traceback__)
            if isinstance(exc, ReplacementRetirementError):
                candidate = None
                self._release_failed_cutover(scene, exc)
            elif not replacement_committed:
                scene.fluidsim.status = "Reset blocked — live solver preserved"
            elif replacement_committed:
                self.session.release(scene, preserve_error=True)
            if candidate is not None:
                discard_prepared_solver(candidate)
            raise
        finally:
            if snapshot is not None:
                self._release_snapshot(snapshot)
