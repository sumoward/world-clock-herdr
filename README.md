# World Clock for Herdr / Pi Swarm

Terminal clock: ANSI coloured one-liner, `--tmux` status-bar format, `--plain` Herdr status, `--json` snapshot, and `--watch` standalone pane. Python 3 stdlib only; no telemetry, no network.

Defaults: **Bangalore** (`Asia/Kolkata`), **Dublin** (`Europe/Dublin`), **New York** (`America/New_York`; Toronto `America/Toronto` also supported via config or `--zone`). Fully configurable: add/remove/reorder zones, custom labels, 12/24-hour, seconds, `theme: auto|light|dark`.

Financial Times palette: light (salmon `#fff1e5`, ink `#33302e`, claret `#990f3d` day / teal `#0d7680` night) and dark (`#1a1817` ground, `#f2e8dd` text, `#e56b8c` day / `#4db6c0` night). Respects `NO_COLOR` and `COLORFGBG`.

## Install / try
```sh
mkdir -p ~/.local/bin ~/.config/world-clock
cp world-clock ~/.local/bin/ && chmod +x ~/.local/bin/world-clock
[ -f ~/.config/world-clock/config.json ] || cp config.default.json ~/.config/world-clock/config.json
```
Paste `tmux.conf.snippet` into `~/.tmux.conf` for tmux / Herdr status bars.

## Usage
- `world-clock` — ANSI coloured one-liner
- `world-clock --tmux` — tmux `#[bg=...,fg=...]` format
- `world-clock --plain` (or `--no-color`) — unstyled one-liner
- `world-clock --json` — JSON snapshot (`utc`, `theme`, `clocks`)
- `world-clock --watch [secs]` — live terminal pane (default 1s; respects `NO_COLOR` and `--plain`)
- `world-clock --check-config` — validate config JSON and IANA zones
- Runtime overrides: `--config PATH`, `--theme auto|light|dark`, `--12h`/`--24h`, `--seconds`/`--no-seconds`, `--zone IANA[=LABEL]` (repeatable)

## Tests
```sh
python3 -m unittest discover -s tests -v
```

## Configure
See [docs/configure.md](docs/configure.md) and [wiki draft](docs/wiki/Configure.md).

## Publish
GitHub repo + release; no marketplace. Nothing published without Brian's approval.

## Licence
MIT — see [LICENSE](LICENSE). Sibling surfaces: [JetBrains](https://github.com/sumoward/world-clock-jetbrains) · [Chrome](https://github.com/sumoward/world-clock-chrome) · [Omarchy](https://github.com/sumoward/omarchy-world-clock) · [Herdr](https://github.com/sumoward/world-clock-herdr).
