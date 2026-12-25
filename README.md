# World Clock for Herdr / Pi Swarm

Terminal clock for Herdr, Pi Swarm and tmux. Python 3 stdlib only; no telemetry, no network.

Defaults: **Bangalore** (`Asia/Kolkata`), **Dublin** (`Europe/Dublin`), **New York** (`America/New_York`; Toronto `America/Toronto` also supported via config or `--zone`). Fully configurable: add/remove/reorder zones, custom labels, 12/24-hour, seconds, `theme: auto|light|dark`.

Financial Times palette: light (salmon `#fff1e5`, ink `#33302e`, claret `#990f3d` day / teal `#0d7680` night) and dark (`#1a1817` ground, `#f2e8dd` text, `#e56b8c` day / `#4db6c0` night). The auto theme uses `COLORFGBG`. A non-empty `NO_COLOR` disables ANSI colours in terminal output, including watch mode, but does not disable tmux `#[bg=...,fg=...]` styling.

## Install / try
```sh
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/world-clock"
mkdir -p "$HOME/.local/bin" "$config_dir"
cp world-clock ~/.local/bin/ && chmod +x ~/.local/bin/world-clock
[ -e "$config_dir/config.json" ] || [ -L "$config_dir/config.json" ] || cp config.default.json "$config_dir/config.json"
```
For a tmux status bar, add [`tmux.conf.snippet`](tmux.conf.snippet) to `~/.tmux.conf`. For a Herdr status command that expects text, use `~/.local/bin/world-clock --plain`. Run `~/.local/bin/world-clock --watch` in a Herdr split or tmux pane for a standalone clock. See the [install guide](docs/install.md).

## Usage
- `world-clock` — ANSI coloured one-liner
- `world-clock --tmux` — tmux `#[bg=...,fg=...]` format
- `world-clock --plain` (or `--no-color` / `--no-colour`) — unstyled one-liner
- `world-clock --json` — JSON snapshot (`utc`, `theme`, `clocks`)
- `world-clock --watch [secs]` — live terminal pane (default 1s; respects `NO_COLOR` and `--plain`)
- `world-clock --check-config` — validate the config file and exit; add `--config PATH` to check another file
- Runtime overrides: `--config PATH`, `--theme auto|light|dark`, `--12h`/`--24h`, `--seconds`/`--no-seconds`, `--zone IANA[=LABEL]` (repeatable)

## Tests
```sh
python3 -m unittest discover -s tests -v
```

## Configure
See the [configuration guide](docs/configure.md) for examples, defaults, and how overrides work. The [docs index](docs/index.md) also links to the in-repo wiki drafts.

## Publish
See the [GitHub release guide](docs/publish.md). There is no external marketplace.

## Licence
MIT — see [LICENSE](LICENSE). Sibling surfaces: [JetBrains](https://github.com/sumoward/world-clock-jetbrains) · [Chrome](https://github.com/sumoward/world-clock-chrome) · [Omarchy](https://github.com/sumoward/omarchy-world-clock) · [Herdr](https://github.com/sumoward/world-clock-herdr).
