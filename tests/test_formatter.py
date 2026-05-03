from datetime import datetime

from budgie_time_calendar.formatter import build_label, tick_interval_seconds


# Sunday, 3 May 2026, 14:30:45 — fixed reference moment for all tests.
NOW = datetime(2026, 5, 3, 14, 30, 45)


def test_default_label_shows_time_and_date():
    label = build_label(
        NOW,
        time_format="%H:%M",
        date_format="%Y-%m-%d",
        show_seconds=False,
        show_date=True,
    )
    assert label == "14:30  2026-05-03"


def test_show_seconds_appends_seconds_to_time():
    label = build_label(
        NOW,
        time_format="%H:%M",
        date_format="",
        show_seconds=True,
        show_date=False,
    )
    assert label == "14:30:45"


def test_show_seconds_does_not_double_up_when_format_already_has_seconds():
    label = build_label(
        NOW,
        time_format="%H:%M:%S",
        date_format="",
        show_seconds=True,
        show_date=False,
    )
    assert label == "14:30:45"


def test_show_date_false_hides_date():
    label = build_label(
        NOW,
        time_format="%H:%M",
        date_format="%Y-%m-%d",
        show_seconds=False,
        show_date=False,
    )
    assert label == "14:30"


def test_empty_date_format_hides_date_even_when_show_date_true():
    label = build_label(
        NOW,
        time_format="%H:%M",
        date_format="",
        show_seconds=False,
        show_date=True,
    )
    assert label == "14:30"


def test_invalid_time_format_returns_literal_format_string():
    # Bad strftime input must not raise — the applet relies on this to avoid
    # crashing the panel when the user types a malformed format in prefs.
    label = build_label(
        NOW,
        time_format="not a format",
        date_format="",
        show_seconds=False,
        show_date=False,
    )
    assert label == "not a format"


def test_tick_interval_is_one_second_when_seconds_shown():
    assert tick_interval_seconds(show_seconds=True) == 1


def test_tick_interval_is_thirty_seconds_when_seconds_hidden():
    assert tick_interval_seconds(show_seconds=False) == 30
