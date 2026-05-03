from datetime import date

import gi

gi.require_version("Budgie", "3.0")
gi.require_version("Gtk", "3.0")

from gi.repository import Budgie, Gtk  # noqa: E402


class CalendarPopover(Budgie.Popover):
    """Popover anchored to the panel button. Shows a Gtk.Calendar plus a
    "Today" button that snaps the calendar back to the current day."""

    __gtype_name__ = "TimeCalendarPopover"

    def __init__(self, relative_to):
        super().__init__(relative_to=relative_to)

        self._calendar = Gtk.Calendar(hexpand=True)
        today_button = Gtk.Button(label="Today")
        today_button.connect("clicked", self._on_today_clicked)

        box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6,
            margin=8,
        )
        box.pack_start(self._calendar, True, True, 0)
        box.pack_start(today_button, False, False, 0)

        self.add(box)
        box.show_all()

    def set_show_week_numbers(self, show: bool) -> None:
        self._calendar.set_property("show-week-numbers", show)

    def reset_to_today(self) -> None:
        self._on_today_clicked(None)

    def _on_today_clicked(self, _button):
        today = date.today()
        # Gtk.Calendar months are zero-indexed.
        self._calendar.select_month(today.month - 1, today.year)
        self._calendar.select_day(today.day)
