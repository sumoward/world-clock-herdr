# World Clock for Herdr / Pi Swarm

![Mock preview — labelled mockup, not a screenshot](../docs/images/herdr-mock.png)

Terminal clock: coloured one-liner, --plain Herdr status, --watch pane, tmux snippet.

Defaults: **Bangalore** (Asia/Kolkata), **Dublin** (Europe/Dublin), **New York** (America/New_York; Toronto America/Toronto one-click swap). Fully configurable: add/remove/reorder zones, custom labels, 12/24-hour, seconds, `theme: auto|light|dark`.

Financial Times look: salmon #fff1e5, ink, claret day / teal night, serif; proper dark variant.

## Install / try
Copy world-clock to PATH, paste tmux.conf.snippet. Tests: python3 -m unittest discover -s herdr/tests.

## Configure
See [../docs/configure.md](../docs/configure.md) and [wiki](../wiki/Configure.md).

## Publish
GitHub repo + release; no marketplace. Nothing published without Brian's approval.

## Licence
MIT — see [../LICENSE](../LICENSE). Part of [World Clock](../README.md).
