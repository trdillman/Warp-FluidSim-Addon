"""Observe the unchanged native viewport gate's terminal ownership ledger."""
import importlib, importlib.util, json, sys
from pathlib import Path
ROOT=Path("E:/fsptledger-20261130")
spec=importlib.util.spec_from_file_location("viewport_gate", ROOT/"tests/acceptance/blender_fspt_async_viewport_acceptance.py")
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
original_prepare=gate.AsyncViewportAcceptance.prepare
def prepare(run):
    original_prepare(run)
    original_unregister=run.addon.unregister
    def unregister():
        original_unregister()
        publication=importlib.import_module(run.addon.__name__+".blender.surface_publication")
        runtime=importlib.import_module(run.addon.__name__+".blender.fspt_device_runtime")
        callbacks=[callback for listeners in publication._subscribers.values()
                   for listener in listeners if (callback:=listener()) is not None
                   and isinstance(getattr(callback,"__self__",None),run.engine.FSPTRenderEngine)]
        observed=dict(view_lifetimes=len(run.engine._VIEW_LIFETIMES),
                      coordinator_views=len(run.engine._COORDINATOR.views),
                      retirement_failures=len(run.engine._COORDINATOR.retirement_failures),
                      failed_finals=len(run.engine._FAILED_FINAL_OWNERS),
                      engine_surface_callbacks=len(callbacks),
                      device_resources=len(runtime._DEVICES))
        out=run.path.with_name("terminal-ledger.json")
        out.write_text(json.dumps(observed,indent=2)+"\n")
        assert all(value==0 for value in observed.values()),observed
    run.addon.unregister=unregister
gate.AsyncViewportAcceptance.prepare=prepare
gate.main()
