"""Which render mesh a scene asks for, kept on the scene so it survives scene switching.

The solver reads ``FLUIDSIM_SURFACE_BACKEND`` when it starts, and the variable cannot
be saved in a .blend. A scene that needs a backend (the Nets Showcase needs Surface
Nets) therefore carries it as a scene property, and the variable is set from that
property each time the scene's solver is admitted. Only a value this module set is
ever cleared, so a backend the artist chose themselves is left alone.
"""

from __future__ import annotations

import os

ENV_VAR = "FLUIDSIM_SURFACE_BACKEND"
SCENE_KEY = "fluidsim_surface_backend"

_set_by_addon = False


def apply(wanted: str | None) -> None:
    """Switch the environment variable to ``wanted``, or undo our own earlier switch."""
    global _set_by_addon
    if wanted:
        os.environ[ENV_VAR] = wanted
        _set_by_addon = True
    elif _set_by_addon:
        os.environ.pop(ENV_VAR, None)
        _set_by_addon = False


def apply_for_scene(scene) -> None:
    """Honor the backend a scene asks for; called when its solver is admitted."""
    try:
        wanted = scene.get(SCENE_KEY)
    except Exception:  # noqa: BLE001 - a scene without custom properties asks for nothing
        wanted = None
    apply(str(wanted) if wanted else None)
