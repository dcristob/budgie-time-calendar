"""Pure-logic helpers for the panel label and tick interval.

Kept free of GTK/GSettings imports so it can be unit-tested without a display.
"""

from datetime import datetime


def build_label(
    now: datetime,
    time_format: str,
    date_format: str,
    show_seconds: bool,
    show_date: bool,
) -> str:
    effective_time_format = time_format
    if show_seconds and "%S" not in effective_time_format:
        effective_time_format = effective_time_format + ":%S"

    time_part = _safe_strftime(now, effective_time_format)

    if show_date and date_format:
        date_part = _safe_strftime(now, date_format)
        return f"{time_part}  {date_part}"
    return time_part


def tick_interval_seconds(show_seconds: bool) -> int:
    return 1 if show_seconds else 30


def _safe_strftime(now: datetime, fmt: str) -> str:
    # strftime can raise ValueError on some platforms for unrecognised
    # directives. The applet must never crash the panel from a tick — fall
    # back to the literal format so the user can see and fix it in prefs.
    try:
        return now.strftime(fmt)
    except (ValueError, TypeError):
        return fmt
