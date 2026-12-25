# Install World Clock for Herdr

You need Python 3 and the system IANA time zone database. From a checkout or an extracted [GitHub release](https://github.com/sumoward/world-clock-herdr/releases), install the script in `~/.local/bin`. To start from the sample config without overwriting your own, follow the copy commands in the [install guide](https://github.com/sumoward/world-clock-herdr/blob/main/docs/install.md). The config file is optional.

- **Herdr text status:** set the status command to `~/.local/bin/world-clock --plain`.
- **tmux status bar:** use [`tmux.conf.snippet`](https://github.com/sumoward/world-clock-herdr/blob/main/tmux.conf.snippet) in `~/.tmux.conf`. It calls `world-clock --tmux`.
- **Standalone clock:** run `~/.local/bin/world-clock --watch` in a Herdr split, tmux pane or terminal. It refreshes every second by default; `~/.local/bin/world-clock --watch 2 --plain` refreshes every two seconds without colour. Press Ctrl+C to stop.
