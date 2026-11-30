"""Removed Blender RNA must not strand independently owned subscriptions."""
from threading import Thread, current_thread, main_thread

import pytest
from test_fspt_engine_boundary import _optional_runtime, adapter  # noqa: F401


def remove_rna(a, monkeypatch):
    state = {'removed': True}
    engine, cls = a.engine, a.module.FSPTRenderEngine
    original = cls.__getattribute__
    def getattribute(self, name):
        if self is engine and state['removed'] and name in {
                '_view', '_unsubscribe', '_device_unsubscribe', '_view_info', 'close'}:
            raise ReferenceError('StructRNA of type FSPTRenderEngine has been removed')
        return original(self, name)
    monkeypatch.setattr(cls, '__getattribute__', getattribute)
    return state


def own_listener(publication, scene, engine):
    return any(getattr(callback, '__self__', None) is engine
               for listener in publication._subscribers.get(publication.id_token(scene), ())
               if (callback := listener()) is not None)


@pytest.mark.parametrize('boundary', ['publication', 'pump', 'history', 'unregister', 'destructor'])
def test_removed_rna_retires_its_subscriptions_without_erasing_peer(adapter, monkeypatch, caplog, boundary):  # noqa: F811
    from fluidSim_warp_blender51.blender import fspt_device_scene
    from fluidSim_warp_blender51.blender import surface_publication as publication

    a = adapter
    runtime = _optional_runtime(a, monkeypatch, enabled=lambda: False)
    a.engine.view_update(a.context, a.graph)
    view = a.engine._view
    device_calls = []
    def withdraw():
        assert current_thread() is main_thread()
        assert view.backend is None
        device_calls.append('withdraw')
    runtime.enabled = lambda: True
    runtime.subscribe = lambda *_, **__: withdraw
    runtime.set_capability = lambda *_, **__: None
    monkeypatch.setattr(fspt_device_scene, 'viewport_capability', lambda _: '')
    a.engine._update_device_demand(a.scene, a.graph.view_layer, a.graph)
    peer_calls = []
    def peer(*args):
        peer_calls.append(args)
    unsubscribe_peer = publication.subscribe_surfaces(a.scene, peer)
    assert own_listener(publication, a.scene, a.engine)
    state = remove_rna(a, monkeypatch)
    try:
        if boundary == 'publication':
            before = a.calls.count('close')
            publication._notify((publication.id_token(a.scene), publication.SurfaceChannel.EVALUATED_MESH),
                                publication.ChannelState())
            assert not view.closed and device_calls == []
            assert a.calls.count('close') == before, 'publication performed GPU retirement'
            a.module._pump_views()
        elif boundary == 'pump':
            a.module._pump_views()
        elif boundary == 'destructor':
            a.module.FSPTRenderEngine.__del__(a.engine)
        else:
            cleanup = a.module.unregister if boundary == 'unregister' else a.module._on_fspt_view_history_pre
            cleanup()
        assert view.closed and view.backend is None
        assert not own_listener(publication, a.scene, a.engine)
        assert device_calls == ['withdraw']
        assert not any('Surface publication observer failed' in row.message for row in caplog.records)
        publication._notify((publication.id_token(a.scene), publication.SurfaceChannel.EVALUATED_MESH),
                            publication.ChannelState())
        assert peer_calls and device_calls == ['withdraw']
    finally:
        state['removed'] = False
        unsubscribe_peer()


def test_worker_publication_defers_removed_owner_retirement_to_main_thread(adapter, monkeypatch, caplog):  # noqa: F811
    from fluidSim_warp_blender51.blender import surface_publication as publication

    a = adapter
    _optional_runtime(a, monkeypatch, enabled=lambda: False)
    a.engine.view_update(a.context, a.graph)
    view = a.engine._view
    state = remove_rna(a, monkeypatch)
    count = a.calls.count('close')
    try:
        worker = Thread(target=publication._notify, args=(
            (publication.id_token(a.scene), publication.SurfaceChannel.EVALUATED_MESH),
            publication.ChannelState()))
        worker.start()
        worker.join(2)
        assert not worker.is_alive()
        assert a.calls.count('close') == count
        a.module._pump_views()
        assert view.closed and view.backend is None
        assert not own_listener(publication, a.scene, a.engine)
        assert not any('Surface publication observer failed' in row.message for row in caplog.records)
    finally:
        state['removed'] = False


def test_observations_skip_removed_rna_without_hiding_healthy_view(adapter, monkeypatch):  # noqa: F811
    a = adapter
    a.engine.view_update(a.context, a.graph)
    state = remove_rna(a, monkeypatch)
    try:
        assert a.module.viewport_observations() == []
    finally:
        state['removed'] = False


def test_partial_engine_close_keeps_subscription_cleanup_reachable(adapter, monkeypatch):  # noqa: F811
    import gc

    from fluidSim_warp_blender51.blender import surface_publication as publication

    a = adapter
    _optional_runtime(a, monkeypatch, enabled=lambda: False)
    a.engine.view_update(a.context, a.graph)
    view = a.engine._view
    # GPU cleanup succeeded, then native RNA disappeared before unsubscribe.
    view.close()
    a.engine._view = None
    del view
    gc.collect()
    state = remove_rna(a, monkeypatch)
    try:
        a.module.unregister()
        assert not own_listener(publication, a.scene, a.engine)
    finally:
        state['removed'] = False


def test_idle_view_keeps_main_thread_retirement_service_armed_for_worker(adapter, monkeypatch):  # noqa: F811
    from fluidSim_warp_blender51.blender import surface_publication as publication

    a = adapter
    _optional_runtime(a, monkeypatch, enabled=lambda: False)
    a.engine.view_update(a.context, a.graph)
    view = a.engine._view
    monkeypatch.setattr(a.engine, '_pump_view', lambda: False)  # Finished sample goal.
    if a.module._pump_views() is None:
        a.timers.discard(a.module._pump_views)  # Blender removes timers returning None.
    state = remove_rna(a, monkeypatch)
    try:
        worker = Thread(target=publication._notify, args=(
            (publication.id_token(a.scene), publication.SurfaceChannel.EVALUATED_MESH),
            publication.ChannelState()))
        worker.start()
        worker.join(2)
        assert not worker.is_alive() and not view.closed
        assert a.module._pump_views in a.timers
        a.module._pump_views()
        assert view.closed and not own_listener(publication, a.scene, a.engine)
    finally:
        state['removed'] = False


def test_failed_orphan_drain_does_not_abort_shared_timer_or_retry_every_tick(adapter, monkeypatch):  # noqa: F811
    a = adapter
    _optional_runtime(a, monkeypatch, enabled=lambda: False)
    a.engine.view_update(a.context, a.graph)
    view, backend = a.engine._view, a.backend
    original_close = backend.close
    attempts = []
    def fail():
        attempts.append(True)
        raise RuntimeError('checked CUDA retirement remains unproven')
    monkeypatch.setattr(backend, 'close', fail)
    state = remove_rna(a, monkeypatch)
    seen = []
    class Peer:
        _view = None
        def _pump_view(self):
            seen.append('healthy peer')
            return False
        def close(self):
            pass
    peer = Peer()
    monkeypatch.setattr(a.module, '_ENGINES', [a.engine, peer])
    try:
        a.module._pump_views()
        a.module._pump_views()
        assert seen == ['healthy peer', 'healthy peer'] and len(attempts) == 1
        assert view.backend is backend and view in a.module._COORDINATOR.retirement_failures
        monkeypatch.setattr(backend, 'close', original_close)
        a.module._on_fspt_view_history_pre()
        assert view.backend is None and view not in a.module._COORDINATOR.retirement_failures
    finally:
        state['removed'] = False
        monkeypatch.setattr(backend, 'close', original_close)
        view.close()
