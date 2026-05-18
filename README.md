# Budgie Time & Calendar

A clean, distribution-agnostic time and calendar applet for the [Budgie Desktop](https://buddiesofbudgie.org/) (10.x).

Shows the current time and date in your panel; click to open a month-calendar popover. Configurable formats, week numbers, and a custom command to run on middle-click (e.g., open your favourite calendar app).

## Installation

Requires Budgie 10.x, GTK 3, GLib, PyGObject, and Meson. All of these are present on any Budgie install — there are no distro-specific dependencies.

### Quick install

```bash
./install.sh
```

Restart `budgie-panel` (or log out and back in), then add the applet via **Budgie Desktop Settings → Panel → Add applet**.

### Manual install

```bash
meson setup build --prefix=/usr
sudo meson install -C build
sudo glib-compile-schemas /usr/share/glib-2.0/schemas
```

### Uninstall

```bash
sudo ./install.sh --uninstall
```

## Configuration

Right-click the applet → Preferences. Available settings:

- Time format (strftime, default `%H:%M`)
- Date format (strftime, default `%a %d %b`; empty hides date)
- Show seconds
- Show date
- Show week numbers in calendar
- Custom command — runs on middle-click (e.g., `gnome-calendar`)

The calendar's first day of week follows your system locale. Explicit override is planned for a future release (Gtk.Calendar in GTK 3 has no public API to set it independently of the locale).

## Development

This project uses [uv](https://github.com/astral-sh/uv) for the contributor workflow (dev virtualenv and running tests). uv is **not** required to install or run the applet — Budgie's plugin host loads the applet under your system Python.

```bash
uv sync --group dev    # create .venv and install pytest
uv run pytest          # run the unit tests
```

## Credits

Inspired by [danielpinto8zz6/budgie-calendar-applet](https://github.com/danielpinto8zz6/budgie-calendar-applet). This project is a from-scratch reimplementation in Python with a tighter feature scope and stricter portability guarantees.

## License

MIT — see [LICENSE](LICENSE).
