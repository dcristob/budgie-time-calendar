from datetime import datetime

import gi

gi.require_version("Budgie", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")

from gi.repository import Budgie, Gdk, Gio, GLib, Gtk  # noqa: E402

from .calendar_popover import CalendarPopover
from .formatter import build_label, tick_interval_seconds
from .settings_dialog import SettingsDialog


class TimeCalendarApplet(Budgie.Applet):
    __gtype_name__ = "TimeCalendarApplet"

    def __init__(self, uuid):
        super().__init__()
        self.uuid = uuid

        self._show_seconds = False
        self._timeout_id = 0
        self._popover_manager = None
        self._custom_command = ""  # GSettings binding lands in Task 10

        self._settings = Gio.Settings.new_with_path(
            "io.github.dcristob.budgie-time-calendar",
            f"/com/solus-project/budgie-panel/instance/time-calendar/{uuid}/",
        )

        self._button = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        self._button.connect("clicked", self._on_button_clicked)
        self._button.connect("button-press-event", self._on_button_press)
        self.add(self._button)

        self._popover = CalendarPopover(self._button)

        self.show_all()

        self._update_label()
        self._reschedule_tick()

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

        if not self._custom_command.strip():
            return True

        try:
            ok, _pid = GLib.spawn_command_line_async(self._custom_command)
            if not ok:
                GLib.warning(
                    f"budgie-time-calendar: custom command did not start: "
                    f"{self._custom_command!r}"
                )
        except GLib.Error as exc:
            GLib.warning(f"budgie-time-calendar: custom command failed: {exc}")
        return True

    def _reschedule_tick(self):
        self._cancel_tick()
        interval = tick_interval_seconds(self._show_seconds)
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
                time_format="%H:%M",
                date_format="%a %d %b",
                show_seconds=self._show_seconds,
                show_date=True,
            )
            self._button.set_label(text)
        except Exception as exc:
            GLib.warning(f"budgie-time-calendar: tick error: {exc}")
