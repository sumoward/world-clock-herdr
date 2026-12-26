# Install World Clock for Herdr

World Clock uses Python 3 and the system IANA time zone database. CI tests Python 3.10, 3.12, and 3.13. If your system lacks the zone database, install your distribution's `tzdata` package.

From the root of the checkout or extracted release archive:

```sh
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/world-clock"
mkdir -p "$HOME/.local/bin" "$config_dir"
cp world-clock ~/.local/bin/ && chmod +x ~/.local/bin/world-clock
[ -e "$config_dir/config.json" ] || [ -L "$config_dir/config.json" ] || cp config.default.json "$config_dir/config.json"
~/.local/bin/world-clock --check-config
```

The copy step leaves an existing config alone. A config file is optional for normal use; see [Configure](configure.md) for how the defaults work.

## Herdr tab bar

Add this to `~/.config/herdr/config.toml` (or `$XDG_CONFIG_HOME/herdr/config.toml` if set). This was verified on Herdr 0.9.5.

```toml
[ui]
tab_bar_right = [
  { type = "command", command = "~/.local/bin/world-clock --plain", interval_seconds = 5, timeout_seconds = 2 },
]
```

If the file already has a `[ui]` section, put `tab_bar_right` in it; if the list already exists, append just the clock entry. Start Herdr, or run `herdr server reload-config` in the running session. The clock appears on the right of the desktop tab bar when there's enough room.

## Other ways to display the clock

- **tmux status bar:** add [`tmux.conf.snippet`](../tmux.conf.snippet) to `~/.tmux.conf`. It calls `world-clock --tmux` for tmux's native status styling.
- **Standalone clock:** run `~/.local/bin/world-clock --watch` in a Herdr split, tmux pane or terminal. It refreshes every second by default; try `~/.local/bin/world-clock --watch 2 --plain` for a two-second refresh without colour. The local date and UTC offset appear when there is room. Press Ctrl+C to stop and return to the previous pane contents, even in plain mode. Redirected output writes plain snapshots instead of redrawing the screen.

In a shell with job control, Ctrl+Z returns you to the shell without losing its output; run `fg` to resume the clock.
