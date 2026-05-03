import gi

gi.require_version("Gtk", "3.0")

from gi.repository import Gio, Gtk  # noqa: E402


class SettingsDialog(Gtk.Grid):
    """Per-instance settings UI embedded by Budgie in its panel preferences.

    Each widget binds directly to the GSettings key, so changes are
    reactive: the applet's `changed::*` handler picks them up.
    """

    __gtype_name__ = "TimeCalendarSettingsDialog"

    def __init__(self, settings: Gio.Settings):
        super().__init__(
            row_spacing=8,
            column_spacing=12,
            margin=12,
        )
        self._settings = settings

        row = 0

        row = self._add_string_row(row, "Time format", "time-format")
        row = self._add_string_row(row, "Date format", "date-format")
        row = self._add_bool_row(row, "Show seconds", "show-seconds")
        row = self._add_bool_row(row, "Show date", "show-date")
        row = self._add_bool_row(row, "Show week numbers", "show-week-numbers")
        # Note: `first-day-of-week` exists in the schema but is not exposed
        # in v0.1 — Gtk.Calendar (GTK 3) derives this from the locale and
        # has no public API to override it. Reintroduce when we ship a
        # custom override mechanism.
        row = self._add_string_row(row, "Custom command (middle-click)", "custom-command")

        self.show_all()

    def _add_string_row(self, row: int, label: str, key: str) -> int:
        self.attach(Gtk.Label(label=label, halign=Gtk.Align.START), 0, row, 1, 1)
        entry = Gtk.Entry(hexpand=True)
        self._settings.bind(key, entry, "text", Gio.SettingsBindFlags.DEFAULT)
        self.attach(entry, 1, row, 1, 1)
        return row + 1

    def _add_bool_row(self, row: int, label: str, key: str) -> int:
        self.attach(Gtk.Label(label=label, halign=Gtk.Align.START), 0, row, 1, 1)
        switch = Gtk.Switch(halign=Gtk.Align.END)
        self._settings.bind(key, switch, "active", Gio.SettingsBindFlags.DEFAULT)
        self.attach(switch, 1, row, 1, 1)
        return row + 1
