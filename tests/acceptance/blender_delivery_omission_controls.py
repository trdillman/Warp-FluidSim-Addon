"""Pool adapter: installed FluidSim public authoring and save/reopen controls.

Structural draw-route coverage is intentionally narrower than GUI usability.
All injected faults are in-process and restored; never edits the source/install.
"""
def run(addon, device):
    import bpy
    import importlib
    import tempfile
    from pathlib import Path
    from types import SimpleNamespace
    package = addon.__name__ if hasattr(addon, '__name__') else str(addon)
    module = importlib.import_module(package)
    if not hasattr(bpy.types.Scene, 'fluidsim'):
        module.register()
    stages = importlib.import_module(package + '.blender.ui_stages')
    wizard = importlib.import_module(package + '.blender.setup_wizard')
    results = {}

    class Layout:
        def __init__(self): self.calls = []
        def row(self, **kw): return self
        def operator(self, name, **kw):
            self.calls.append(name)
            return SimpleNamespace()

    def ui_assert():
        layout = Layout()
        stages.draw_guided_setup_buttons(layout)
        assert 'fluidsim.setup_scene' in layout.calls, 'missing authoring UI route'

    def reset():
        scene = bpy.data.scenes.new('Delivery pilot')
        bpy.context.window.scene = scene
        bpy.ops.mesh.primitive_cube_add()

    def authored_assert():
        domain = bpy.context.scene.fluidsim.domain_object
        assert domain is not None and domain.name in bpy.context.scene.objects, 'FINISHED without authored domain'
        return domain

    ui_assert()
    original = stages.draw_guided_setup_buttons
    try:
        stages.draw_guided_setup_buttons = lambda *a, **k: None
        try: ui_assert()
        except AssertionError as exc: results['missing_ui_detected'] = str(exc)
        else: raise AssertionError('missing UI fault escaped')
    finally: stages.draw_guided_setup_buttons = original

    reset()
    assert bpy.ops.fluidsim.setup_scene(start_preview=False) == {'FINISHED'}
    domain = authored_assert()
    settings = domain.fluidsim_domain
    expected = 37
    settings.resolution_divisions = expected
    target = Path(tempfile.mkdtemp(prefix='delivery-pilot-')) / 'authored.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    assert authored_assert().fluidsim_domain.resolution_divisions == expected, 'baseline persistence failed'
    results['baseline_authoring_persistence'] = 'PASS'
    # Actual persisted property fault, then reopen through Blender, same assertion.
    domain = authored_assert()
    domain.fluidsim_domain.resolution_divisions = 12
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    bpy.ops.wm.open_mainfile(filepath=str(target))
    try:
        assert authored_assert().fluidsim_domain.resolution_divisions == expected, 'persisted authored value changed'
    except AssertionError as exc: results['persistence_fault_detected'] = str(exc)
    else: raise AssertionError('persistence fault escaped')

    # Replace the production operation's setup owner with a no-op success result.
    # Public operator still returns FINISHED, so output assertions must reject it.
    reset()
    original_setup = wizard.setup_selected
    def false_setup(*args, **kwargs):
        return SimpleNamespace(message='Injected false success', warnings=(), capacity_message='')
    try:
        wizard.setup_selected = false_setup
        status = bpy.ops.fluidsim.setup_scene(start_preview=False)
        assert status == {'FINISHED'}, 'fault must reach misleading success'
        try: authored_assert()
        except AssertionError as exc: results['false_success_detected'] = str(exc)
        else: raise AssertionError('false success fault escaped')
    finally: wizard.setup_selected = original_setup
    results['environment'] = {'blender': bpy.app.version_string, 'device': str(device),
                              'module': str(module.__file__), 'background': bpy.app.background}
    results['limits'] = 'Public operator and structural UI route only; actual GUI discoverability and undo NOT VERIFIED.'
    return results
