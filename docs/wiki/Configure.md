# Configure World Clock for Herdr

The JSON config lives at `$XDG_CONFIG_HOME/world-clock/config.json`, or `~/.config/world-clock/config.json` if `XDG_CONFIG_HOME` is unset or empty. Use `--config PATH` to select another file.

The [sample config](https://github.com/sumoward/world-clock-herdr/blob/main/config.default.json) matches the defaults: 24-hour time, no seconds, auto theme, and Bangalore (`Asia/Kolkata`), Dublin (`Europe/Dublin`) and New York (`America/New_York`), in that order. Toronto (`America/Toronto`) can be added but is not a default.

Use `world-clock --check-config` to validate the selected file; it reports an error if the file is missing or invalid. Normal clock output instead falls back to defaults for missing or unreadable config, uses defaults for invalid settings, and skips invalid zone entries. If no zones remain, it uses the default list.

Use repeatable `--zone IANA[=LABEL]` flags to replace the whole configured zone list for one run:

```sh
world-clock --plain --zone Europe/Dublin=Dublin --zone America/Toronto=Toronto
```

A non-empty `NO_COLOR` disables ANSI colours, including in watch mode, but does not disable tmux status styling. See the [configuration guide](https://github.com/sumoward/world-clock-herdr/blob/main/docs/configure.md) for the available settings and overrides.
