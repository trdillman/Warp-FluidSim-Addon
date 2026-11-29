"""Which render mesh a scene asks for, kept on the scene so it survives scene switching.

The solver reads ``FLUIDSIM_SURFACE_BACKEND`` when it starts, and the variable cannot
be saved in a .blend. A scene that needs a backend (the Nets Showcase needs Surface
Nets) therefore carries it as a scene property, and the variable is set from that
property each time the scene's solver is admitted. A backend the artist chose themselves is put back when the scene no longer asks for one.
"""

from __future__ import annotations

import os

ENV_VAR = "FLUIDSIM_SURFACE_BACKEND"
SCENE_KEY = "fluidsim_surface_backend"

_set_by_addon = False
# What the variable held (None: unset) before the add-on took it over, put back afterwards.
_previous: str | None = None


def apply(wanted: str | None) -> None:
    """Switch the environment variable to ``wanted``, or give it back to the artist."""
    global _set_by_addon, _previous
    if wanted:
        if not _set_by_addon:
            _previous = os.environ.get(ENV_VAR)
        os.environ[ENV_VAR] = wanted
        _set_by_addon = True
    elif _set_by_addon:
        if _previous is None:
            os.environ.pop(ENV_VAR, None)
        else:
            os.environ[ENV_VAR] = _previous
        _set_by_addon = False
        _previous = None


def snapshot() -> tuple:
    """The variable's current state, to put back if an admission is refused."""
    return (os.environ.get(ENV_VAR), _set_by_addon, _previous)


def restore(state: tuple) -> None:
    global _set_by_addon, _previous
    value, _set_by_addon, _previous = state
    if value is None:
        os.environ.pop(ENV_VAR, None)
    else:
        os.environ[ENV_VAR] = value


def apply_for_scene(scene) -> None:
    """Honor the backend a scene asks for; called when its solver is admitted."""
    try:
        wanted = scene.get(SCENE_KEY)
    except Exception:  # noqa: BLE001 - a scene without custom properties asks for nothing
        wanted = None
    apply(str(wanted) if wanted else None)
