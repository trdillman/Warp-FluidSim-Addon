"""One failing line in a panel must not blank the rest of the panel.

The Demo Gallery showed only its first demo because Blender stops a panel draw
at the first exception (there, an unknown icon name). Every FluidSim panel is
wrapped at registration so a failure keeps what was drawn and adds one error
line instead.
"""

from __future__ import annotations

from types import SimpleNamespace

from fluidSim_warp_blender51.unregister_guard import guard_panel_draw


class _Layout:
    def __init__(self, log):
        self.log = log
        self.active = True

    def label(self, *, text="", **_kwargs):
        self.log.append(text)

    def row(self, **_kwargs):
        return _Layout(self.log)


def _panel(draw):
    cls = type("FLUIDSIM_PT_probe", (), {"draw": draw})
    guard_panel_draw(cls)
    panel = cls()
    log = []
    panel.layout = _Layout(log)
    return cls, panel, log


def test_a_failing_draw_keeps_earlier_rows_and_shows_an_error(capsys):
    def draw(self, _context):
        self.layout.label(text="first row")
        raise TypeError('enum "WATER" not found')

    _cls, panel, log = _panel(draw)
    panel.draw(SimpleNamespace())
    assert log[0] == "first row"
    assert "could not be shown" in log[1]
    assert "WATER" in log[2]
    # Printed once, not every redraw.
    panel.draw(SimpleNamespace())
    assert capsys.readouterr().out.count("failed to draw") == 1


def test_guard_is_idempotent_and_keeps_working_draws_untouched():
    def draw(self, _context):
        self.layout.label(text="ok")

    cls, panel, log = _panel(draw)
    wrapped = cls.draw
    guard_panel_draw(cls)
    assert cls.draw is wrapped and cls.draw.__wrapped__ is draw
    panel.draw(SimpleNamespace())
    assert log == ["ok"]
