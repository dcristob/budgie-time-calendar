#!/usr/bin/env bash
set -euo pipefail

PLUGIN_NAME="budgie-time-calendar"
PREFIX="/usr"
SCHEMA_ID="io.github.dcristob.budgie-time-calendar"
SCHEMA_DIR="$PREFIX/share/glib-2.0/schemas"

usage() {
    cat <<EOF
Usage: $(basename "$0") [--uninstall]

Install (default) or uninstall the $PLUGIN_NAME Budgie applet.

Options:
  --uninstall    Remove the applet from the system
  -h, --help     Show this message
EOF
}

die() {
    echo "Error: $*" >&2
    exit 1
}

check_deps() {
    command -v meson >/dev/null || die "meson is required but not installed"
    pkg-config --exists budgie-3.0 2>/dev/null || die "budgie-3.0 development files not found"
}

require_root() {
    if [ "$(id -u)" -ne 0 ]; then
        die "This operation requires root. Re-run with sudo."
    fi
}

do_install() {
    check_deps

    echo "==> Setting up build directory..."
    meson setup build --prefix="$PREFIX" "$@"

    echo "==> Installing files..."
    sudo meson install -C build

    echo "==> Compiling GSettings schemas..."
    sudo glib-compile-schemas "$SCHEMA_DIR"

    echo ""
    echo "Installed successfully. Restart the panel to pick up the applet:"
    echo "  nohup budgie-panel --replace >/dev/null 2>&1 &"
    echo ""
    echo "Then add it via Budgie Desktop Settings > Panel > Add applet."
}

do_uninstall() {
    require_root

    LIBDIR="$PREFIX/$(pkg-config --variable=libdir budgie-3.0 2>/dev/null || echo 'lib')"
    PLUGIN_DIR="$LIBDIR/budgie-desktop/plugins/$PLUGIN_NAME"

    if [ -d "$PLUGIN_DIR" ]; then
        echo "==> Removing plugin files from $PLUGIN_DIR..."
        rm -r "$PLUGIN_DIR"
    else
        echo "Plugin directory not found at $PLUGIN_DIR (already removed?)"
    fi

    SCHEMA_FILE="$SCHEMA_DIR/${SCHEMA_ID}.gschema.xml"
    if [ -f "$SCHEMA_FILE" ]; then
        echo "==> Removing schema..."
        rm "$SCHEMA_FILE"
        glib-compile-schemas "$SCHEMA_DIR"
    else
        echo "Schema not found at $SCHEMA_FILE (already removed?)"
    fi

    echo ""
    echo "Uninstalled successfully. Restart the panel to finalize:"
    echo "  nohup budgie-panel --replace >/dev/null 2>&1 &"
}

UNINSTALL=0
EXTRA_ARGS=()

for arg in "$@"; do
    case "$arg" in
        --uninstall) UNINSTALL=1 ;;
        -h|--help)   usage; exit 0 ;;
        *)           EXTRA_ARGS+=("$arg") ;;
    esac
done

if [ "$UNINSTALL" -eq 1 ]; then
    do_uninstall
else
    do_install "${EXTRA_ARGS[@]}"
fi
