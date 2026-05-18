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

        self._time_label = Gtk.Label()
        self._date_label = Gtk.Label()
        self._label_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8,
        )
        self._label_box.pack_start(self._time_label, False, False, 0)
        self._label_box.pack_start(self._date_label, False, False, 0)
        self._button.add(self._label_box)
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

    def do_panel_position_changed(self, position):
        vertical = position in (
            Budgie.PanelPosition.LEFT,
            Budgie.PanelPosition.RIGHT,
        )
        if self._settings.get_boolean("orientation-aware") and vertical:
            self._label_box.set_orientation(Gtk.Orientation.VERTICAL)
            self._label_box.set_spacing(0)
        else:
            self._label_box.set_orientation(Gtk.Orientation.HORIZONTAL)
            self._label_box.set_spacing(8)
        self._update_label()

    def do_destroy(self):
        self._cancel_tick()
        Budgie.Applet.do_destroy(self)

    # Settings reactivity ------------------------------------------------

    def _on_settings_changed(self, _settings, key):
        if key == "show-seconds":
            self._reschedule_tick()
        if key == "show-week-numbers":
            self._apply_popover_settings()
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
        if event.button == Gdk.BUTTON_MIDDLE:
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

        if event.button == Gdk.BUTTON_SECONDARY:
            self._show_about_menu(event)
            return True

        return False

    def _show_about_menu(self, event):
        menu = Gtk.Menu()
        about_item = Gtk.MenuItem(label="About Time & Calendar")
        about_item.connect("activate", self._on_about_activated)
        menu.append(about_item)
        menu.show_all()
        menu.popup_at_pointer(event)

    def _on_about_activated(self, _item):
        dialog = Gtk.AboutDialog(
            program_name="Time & Calendar",
            version="0.1.0",
            comments="Time, date and calendar applet for the Budgie panel.",
            website="https://github.com/dcristob/budgie-time-calendar",
            license_type=Gtk.License.MIT_X11,
            authors=["David Cristóbal"],
            transient_for=self.get_toplevel(),
            logo_icon_name="x-office-calendar",
        )
        dialog.run()
        dialog.destroy()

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
            now = datetime.now()
            time_text = build_label(
                now,
                time_format=self._settings.get_string("time-format"),
                date_format="",
                show_seconds=self._settings.get_boolean("show-seconds"),
                show_date=False,
            )
            date_format = self._settings.get_string("date-format")
            show_date = self._settings.get_boolean("show-date") and bool(date_format)

            self._time_label.set_text(time_text)
            self._date_label.set_text(now.strftime(date_format) if show_date else "")
            self._date_label.set_visible(show_date)
        except Exception as exc:
            GLib.warning(f"budgie-time-calendar: tick error: {exc}")
