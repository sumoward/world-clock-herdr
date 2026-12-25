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

- **Herdr text status:** use `~/.local/bin/world-clock --plain` as the status command.
- **tmux status bar:** add [`tmux.conf.snippet`](../tmux.conf.snippet) to `~/.tmux.conf`. It calls `world-clock --tmux` for tmux's native status styling.
- **Standalone clock:** run `~/.local/bin/world-clock --watch` in a Herdr split, tmux pane or terminal. It refreshes every second by default; try `~/.local/bin/world-clock --watch 2 --plain` for a two-second refresh without colour. The local date and UTC offset appear when there is room. Press Ctrl+C to stop.
