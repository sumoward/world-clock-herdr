# Install World Clock for Herdr

You need Python 3 and the system IANA time zone database. From a checkout or an extracted [GitHub release](https://github.com/sumoward/world-clock-herdr/releases), install the script in `~/.local/bin`. To start from the sample config without overwriting your own, follow the copy commands in the [install guide](https://github.com/sumoward/world-clock-herdr/blob/main/docs/install.md). The config file is optional.

## Herdr tab bar

Add the following to `~/.config/herdr/config.toml` (or `$XDG_CONFIG_HOME/herdr/config.toml` if set). This was verified on Herdr 0.9.5.

```toml
[ui]
tab_bar_right = [
  { type = "command", command = "~/.local/bin/world-clock --plain", interval_seconds = 5, timeout_seconds = 2 },
]
```

Reuse the existing `[ui]` section and append to an existing `tab_bar_right` list rather than duplicating either. Start Herdr or run `herdr server reload-config` in the running session.

## Other ways to display the clock

- **tmux status bar:** use [`tmux.conf.snippet`](https://github.com/sumoward/world-clock-herdr/blob/main/tmux.conf.snippet) in `~/.tmux.conf`. It calls `world-clock --tmux`.
- **Standalone clock:** run `~/.local/bin/world-clock --watch` in a Herdr split, tmux pane or terminal. It refreshes every second by default; `~/.local/bin/world-clock --watch 2 --plain` refreshes every two seconds without colour. Press Ctrl+C to stop and return to the previous pane contents. Redirected output writes plain snapshots.

In a shell with job control, Ctrl+Z returns you to the shell without losing its output; run `fg` to resume the clock.
