import gi

gi.require_version("Budgie", "3.0")
gi.require_version("Gtk", "3.0")

from gi.repository import GObject, Budgie  # noqa: E402

from .applet import TimeCalendarApplet  # noqa: F401, E402


class TimeCalendarPlugin(GObject.Object, Budgie.Plugin):
    """Plugin descriptor — Budgie's libpeas host instantiates this and asks
    it to produce applet instances per panel slot."""

    __gtype_name__ = "TimeCalendarPlugin"

    def do_get_panel_widget(self, uuid):
        return TimeCalendarApplet(uuid)
