# Manual Testing Checklist

The pure-logic parts of this applet (label assembly, tick interval) are covered by `pytest`. The GTK / Budgie integration parts cannot be meaningfully unit-tested without a live panel, so this checklist must be run before every release.

## Setup

```bash
meson setup build --prefix=/usr
sudo meson install -C build
nohup budgie-panel --replace >/dev/null 2>&1 &
```

Add the applet via Budgie Desktop Settings → Panel → Add applet.

## Checks

- [ ] Applet appears in the "Add applet" list as **Time & Calendar**.
- [ ] Once added, the panel shows the current time and date.
- [ ] The label updates within one minute of the wall clock changing.
- [ ] Left-click toggles a popover anchored to the applet button.
- [ ] The popover shows a calendar with the current month and today highlighted.
- [ ] The "Today" button snaps the calendar back to today after navigating away.
- [ ] Right-click → **About Time & Calendar** opens the About dialog.
- [ ] Settings dialog (gear icon in panel preferences) shows all expected rows.
- [ ] Toggling **Show seconds** updates the label live and switches tick speed.
- [ ] Toggling **Show date** hides/shows the date portion live.
- [ ] Toggling **Show week numbers** updates the popover live.
- [ ] Calendar's first day of week matches the system locale (no override UI in v0.1).
- [ ] Setting a custom command (e.g., `xterm`) and middle-clicking the applet runs it.
- [ ] Empty custom command + middle-click does nothing (no crash).
- [ ] Bad time format (e.g., `not a format`) renders literally; applet does not crash.
- [ ] Adding two applet instances on different panels: each respects its own settings independently.
- [ ] Move panel to left/right: with `orientation-aware` on, date stacks below time.
- [ ] Suspend laptop, resume: label resyncs to the correct wall-clock time within one tick.
- [ ] `journalctl --user -t budgie-panel` shows no exceptions from `budgie-time-calendar`.
