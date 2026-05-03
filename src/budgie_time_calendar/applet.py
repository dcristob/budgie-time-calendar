from datetime import datetime

import gi

gi.require_version("Budgie", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")

from gi.repository import Budgie, Gdk, Gio, GLib, Gtk  # noqa: E402

from .calendar_popover import CalendarPopover
from .formatter import build_label, tick_interval_seconds
from .settings_dialog import SettingsDialog


SCHEMA_ID = "io.github.dcristob.budgie-time-calendar"
SETTINGS_PATH_PREFIX = "/com/solus-project/budgie-panel/instance/time-calendar/"


class TimeCalendarApplet(Budgie.Applet):
    __gtype_name__ = "TimeCalendarApplet"

    def __init__(self, uuid):
        super().__init__()
        self.uuid = uuid

        self._timeout_id = 0
        self._popover_manager = None

        self._settings = Gio.Settings.new_with_path(
            SCHEMA_ID, f"{SETTINGS_PATH_PREFIX}{uuid}/"
        )
        self._settings.connect("changed", self._on_settings_changed)

        self._button = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        self._button.connect("clicked", self._on_button_clicked)
        self._button.connect("button-press-event", self._on_button_press)
        self.add(self._button)

        self._popover = CalendarPopover(self._button)
        self._apply_popover_settings()

        self.show_all()

        self._update_label()
        self._reschedule_tick()

    # Budgie integration -------------------------------------------------

    def do_update_popovers(self, manager):
        manager.register_popover(self._button, self._popover)
        self._popover_manager = manager

    def do_supports_settings(self):
        return True

    def do_get_settings_ui(self):
        return SettingsDialog(self._settings)

    def do_destroy(self):
        self._cancel_tick()
        Budgie.Applet.do_destroy(self)

    # Settings reactivity ------------------------------------------------

    def _on_settings_changed(self, _settings, key):
        if key == "show-seconds":
            self._reschedule_tick()
        if key == "show-week-numbers":
            self._apply_popover_settings()
        # All keys can affect the rendered label, so re-render unconditionally.
        self._update_label()

    def _apply_popover_settings(self):
        self._popover.set_show_week_numbers(
            self._settings.get_boolean("show-week-numbers")
        )

    # Click handling -----------------------------------------------------

    def _on_button_clicked(self, _button):
        if self._popover_manager is None:
            return
        if self._popover.get_visible():
            self._popover.hide()
        else:
            self._popover.reset_to_today()
            self._popover_manager.show_popover(self._button)

    def _on_button_press(self, _button, event):
        if event.button != Gdk.BUTTON_MIDDLE:
            return False

        command = self._settings.get_string("custom-command").strip()
        if not command:
            return True

        try:
            ok, _pid = GLib.spawn_command_line_async(command)
            if not ok:
                GLib.warning(
                    f"budgie-time-calendar: custom command did not start: {command!r}"
                )
        except GLib.Error as exc:
            GLib.warning(f"budgie-time-calendar: custom command failed: {exc}")
        return True

    # Tick + render ------------------------------------------------------

    def _reschedule_tick(self):
        self._cancel_tick()
        interval = tick_interval_seconds(
            self._settings.get_boolean("show-seconds")
        )
        self._timeout_id = GLib.timeout_add_seconds(interval, self._on_tick)

    def _cancel_tick(self):
        if self._timeout_id:
            GLib.source_remove(self._timeout_id)
            self._timeout_id = 0

    def _on_tick(self):
        self._update_label()
        return GLib.SOURCE_CONTINUE

    def _update_label(self):
        try:
            text = build_label(
                datetime.now(),
                time_format=self._settings.get_string("time-format"),
                date_format=self._settings.get_string("date-format"),
                show_seconds=self._settings.get_boolean("show-seconds"),
                show_date=self._settings.get_boolean("show-date"),
            )
            self._button.set_label(text)
        except Exception as exc:
            GLib.warning(f"budgie-time-calendar: tick error: {exc}")
