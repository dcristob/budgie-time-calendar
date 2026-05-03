from datetime import datetime

import gi

gi.require_version("Budgie", "3.0")
gi.require_version("Gtk", "3.0")

from gi.repository import Budgie, Gtk  # noqa: E402

from .formatter import build_label


class TimeCalendarApplet(Budgie.Applet):
    """Panel applet showing time and date. Calendar popover and settings
    are wired up in later tasks."""

    __gtype_name__ = "TimeCalendarApplet"

    def __init__(self, uuid):
        super().__init__()
        self.uuid = uuid

        self._button = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        self._button.set_label(self._render_label())
        self.add(self._button)
        self.show_all()

    def _render_label(self) -> str:
        return build_label(
            datetime.now(),
            time_format="%H:%M",
            date_format="%a %d %b",
            show_seconds=False,
            show_date=True,
        )
