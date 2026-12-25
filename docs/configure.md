# Configure World Clock for Herdr

World Clock reads UTF-8 JSON at `$XDG_CONFIG_HOME/world-clock/config.json`, or `~/.config/world-clock/config.json` if `XDG_CONFIG_HOME` is unset or empty. Use `--config PATH` to select another file.

## Defaults

[`config.default.json`](../config.default.json) matches the built-in settings: 24-hour time (`hour12: false`), no seconds (`showSeconds: false`), and `theme: auto`. The zones, in order, are:

| Label | IANA zone |
| --- | --- |
| Bangalore | `Asia/Kolkata` |
| Dublin | `Europe/Dublin` |
| New York | `America/New_York` |

Add or reorder entries in the `zones` list to customize the display. Toronto (`America/Toronto`) is supported if you add it; it is not a default. The IANA database handles daylight saving time. Claret indicates local time from 07:00 up to but not including 19:00; teal indicates the other hours.

Set `theme` to `light`, `dark`, or `auto` (the default). Auto uses `COLORFGBG` to select a light palette on a light background and otherwise uses dark. A non-empty `NO_COLOR` disables ANSI colours, including in watch mode, but leaves `--tmux` styling intact.

## Validate a file

From the checkout:

```sh
./world-clock --check-config --config config.default.json
```

`--check-config` exits with status 0 on success or 1 for a missing, unreadable, or invalid file. It checks the file itself, not CLI overrides. If present, `hour12` and `showSeconds` must be JSON booleans, and `zones` must be a non-empty list of entries with valid IANA zone names.

Normal clock output is more forgiving: an unreadable or malformed file falls back to defaults, invalid settings use their defaults, and invalid zone entries are skipped. The default zones are used if no valid entries remain.

## Override settings for one run

```sh
./world-clock --plain --12h --seconds --zone Europe/Dublin=Dublin --zone America/Toronto=Toronto
```

Each `--zone IANA[=LABEL]` adds an entry to the replacement list in the order given. Even one `--zone` replaces the entire configured list; it does not append to it. When omitted, the label uses the IANA name. You can also override the theme with `--theme auto|light|dark`, select `--12h` or `--24h`, and toggle seconds with `--seconds` or `--no-seconds` without editing the file.
