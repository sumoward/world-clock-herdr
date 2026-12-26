import importlib.util
import io
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from unittest import mock

SCRIPT = pathlib.Path(__file__).parent.parent / "world-clock"
DEFAULT_CONFIG = pathlib.Path(__file__).parent.parent / "config.default.json"

spec = importlib.util.spec_from_loader("wc", loader=None)
wc = importlib.util.module_from_spec(spec)
exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), wc.__dict__)


class TestHerdrClock(unittest.TestCase):
    def test_plain_line(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        self.assertEqual(
            wc.line(now=noon, cfg=dict(wc.DEFAULTS), colour=False),
            "Bangalore 17:30  ·  Dublin 12:00  ·  New York 07:00",
        )

    def test_12h_and_seconds_locale_independent(self):
        midnight = datetime(2026, 12, 24, 0, 5, 9, tzinfo=timezone.utc)
        cfg = {
            **wc.DEFAULTS,
            "hour12": True,
            "showSeconds": True,
            "zones": [
                {"zone": "UTC", "label": "UTC"},
                {"zone": "Asia/Kolkata", "label": "Bangalore"},
                {"zone": "America/New_York", "label": "New York"},
            ],
        }
        cs = wc.clocks(midnight, cfg)
        self.assertEqual(cs[0]["time"], "12:05:09 AM")
        self.assertEqual(cs[1]["time"], "05:35:09 AM")
        self.assertEqual(cs[2]["time"], "07:05:09 PM")

        noon = datetime(2026, 12, 24, 12, 0, 0, tzinfo=timezone.utc)
        cs_noon = wc.clocks(noon, cfg)
        self.assertEqual(cs_noon[0]["time"], "12:00:00 PM")

    def test_dst_summer_vs_winter(self):
        winter = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
        summer = datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc)
        w = {c["label"]: c for c in wc.clocks(winter, dict(wc.DEFAULTS))}
        s = {c["label"]: c for c in wc.clocks(summer, dict(wc.DEFAULTS))}
        self.assertEqual(w["Dublin"]["offset"], "UTC+00:00")
        self.assertEqual(s["Dublin"]["offset"], "UTC+01:00")
        self.assertEqual(w["New York"]["offset"], "UTC-05:00")
        self.assertEqual(s["New York"]["offset"], "UTC-04:00")
        self.assertEqual(w["Bangalore"]["offset"], "UTC+05:30")
        self.assertEqual(s["Bangalore"]["offset"], "UTC+05:30")

    def test_daytime_boundaries(self):
        cfg = {**wc.DEFAULTS, "zones": [{"zone": "UTC", "label": "UTC"}]}
        for hour, minute, expected in (
            (6, 59, False),
            (7, 0, True),
            (18, 59, True),
            (19, 0, False),
        ):
            dt = datetime(2026, 12, 24, hour, minute, tzinfo=timezone.utc)
            self.assertEqual(wc.clocks(dt, cfg)[0]["daytime"], expected)

    def test_themes_ansi_and_tmux_no_duplicate_prefix(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NO_COLOR", None)
            for theme in ("light", "dark"):
                cfg = {**wc.DEFAULTS, "theme": theme}
                self.assertEqual(wc.resolve_theme(cfg), theme)
                ansi_out = wc.line(now=noon, cfg=cfg)
                self.assertIn("\x1b[", ansi_out)
                self.assertEqual(ansi_out.count(wc.PALETTES[theme]["bg"]), 1)
                tmux_out = wc.line(now=noon, cfg=cfg, fmt="tmux")
                self.assertIn("#[bg=", tmux_out)
                self.assertNotIn("\x1b[", tmux_out)
                self.assertEqual(tmux_out.count("#[bg="), 1)

    def test_tmux_escapes_hash_in_labels(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        cfg = {
            **wc.DEFAULTS,
            "theme": "dark",
            "zones": [{"zone": "UTC", "label": "Ops #1 #(id)"}],
        }
        tmux_out = wc.line(now=noon, cfg=cfg, fmt="tmux")
        self.assertIn("Ops ##1 ##(id)", tmux_out)
        self.assertNotIn("Ops #1", tmux_out)

    def test_colorfgbg_auto_theme(self):
        cfg = {**wc.DEFAULTS, "theme": "auto"}
        cases = [
            ("0;15", "light"),
            ("0;7", "light"),
            ("0;default;15", "light"),
            ("15;0", "dark"),
            ("7;8", "dark"),
            ("", "dark"),
            ("garbage", "dark"),
        ]
        for val, expected in cases:
            with mock.patch.dict(os.environ, {"COLORFGBG": val}):
                self.assertEqual(wc.resolve_theme(cfg), expected, f"COLORFGBG={val!r}")

    def test_no_color_env(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            out = wc.line(now=noon, cfg=dict(wc.DEFAULTS), colour=True)
            self.assertNotIn("\x1b[", out)

    def test_load_config_malformed_and_sanitization(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "config.json")
            for payload in ("[]", "null", '{"zones": 123}', '{"zones": [{"zone": ""}]}'):
                with open(p, "w", encoding="utf-8") as f:
                    f.write(payload)
                cfg = wc.load_config(p)
                self.assertEqual(len(cfg["zones"]), 3)
                self.assertIsNot(cfg["zones"], wc.DEFAULTS["zones"])

            # Non-boolean strings must not coerce to True; whitespace/controls sanitized; UTF-8 works
            rich = {
                "hour12": "false",
                "showSeconds": "no",
                "theme": "invalid",
                "zones": [
                    {"zone": " America/Sao_Paulo ", "label": "São\x1b[31m\n Paulo"},
                    {"zone": "Europe/Zurich", "label": "   "},
                ],
            }
            with open(p, "w", encoding="utf-8") as f:
                json.dump(rich, f, ensure_ascii=False)
            cfg = wc.load_config(p)
            self.assertFalse(cfg["hour12"])
            self.assertFalse(cfg["showSeconds"])
            self.assertEqual(cfg["theme"], "auto")
            self.assertEqual(cfg["zones"][0], {"zone": "America/Sao_Paulo", "label": "São[31m Paulo"})
            self.assertEqual(cfg["zones"][1], {"zone": "Europe/Zurich", "label": "Europe/Zurich"})

    def test_validate_config(self):
        ok, msgs = wc.validate_config(str(DEFAULT_CONFIG))
        self.assertTrue(ok, msgs)

        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "nope.json")
            ok, msgs = wc.validate_config(missing)
            self.assertFalse(ok)
            self.assertIn("not found", msgs[0])

            bad = os.path.join(d, "bad.json")
            with open(bad, "w", encoding="utf-8") as f:
                json.dump({
                    "hour12": "yes",
                    "theme": "sepia",
                    "zones": [{"zone": "Mars/Olympus_Mons"}],
                }, f)
            ok, msgs = wc.validate_config(bad)
            self.assertFalse(ok)
            joined = "\n".join(msgs)
            self.assertIn("hour12", joined)
            self.assertIn("theme", joined)
            self.assertIn("Mars/Olympus_Mons", joined)

    def test_watch_no_color_flicker_free_and_sigterm(self):
        buf = io.StringIO()
        with (
            mock.patch.object(buf, "isatty", return_value=True),
            mock.patch.dict(os.environ, {"NO_COLOR": "1"}),
            mock.patch.object(wc.time, "sleep", side_effect=KeyboardInterrupt),
            redirect_stdout(buf),
        ):
            wc.watch(1.0, cfg_path=str(DEFAULT_CONFIG), colour=True)
        out = buf.getvalue()
        self.assertIn("\x1b[?25l", out)
        self.assertIn("\x1b[?25h", out)
        self.assertNotIn("\x1b[2J", out)
        self.assertIn("\x1b[K", out)
        self.assertNotIn("48;2;", out)
        self.assertTrue(out.startswith("\x1b[?1049h\x1b[?25l\x1b[H"))
        self.assertTrue(out.endswith("\x1b[0m\x1b[?1049l\x1b[?25h"))

        # SIGTERM restores cursor cleanly
        buf2 = io.StringIO()
        orig_handler = signal.getsignal(signal.SIGTERM)

        def send_sigterm(_interval):
            os.kill(os.getpid(), signal.SIGTERM)

        with (
            mock.patch.object(buf2, "isatty", return_value=True),
            mock.patch.object(wc.time, "sleep", side_effect=send_sigterm),
            redirect_stdout(buf2),
        ):
            wc.watch(1.0, cfg_path=str(DEFAULT_CONFIG), colour=False)
        self.assertIn("\x1b[?25h", buf2.getvalue())
        self.assertIn("\x1b[?1049h", buf2.getvalue())
        self.assertIn("\x1b[?1049l", buf2.getvalue())
        self.assertEqual(signal.getsignal(signal.SIGTERM), orig_handler)

    @unittest.skipUnless(hasattr(signal, "SIGTSTP"), "requires job control")
    def test_watch_restores_terminal_on_suspend_and_resume(self):
        buf = io.StringIO()
        signum = signal.SIGTSTP
        original_handler = signal.getsignal(signum)
        enter = "\x1b[?1049h\x1b[?25l"
        leave = "\x1b[0m\x1b[?1049l\x1b[?25h"

        def stop_process(pid, sent_signal):
            self.assertEqual((pid, sent_signal), (os.getpid(), signum))
            self.assertIs(signal.getsignal(signum), signal.SIG_DFL)
            self.assertTrue(buf.getvalue().endswith(leave))

        def suspend(_interval):
            handler = signal.getsignal(signum)
            handler(signum, None)
            self.assertIs(signal.getsignal(signum), handler)
            self.assertTrue(buf.getvalue().endswith(leave + enter))
            raise KeyboardInterrupt

        with (
            mock.patch.object(buf, "isatty", return_value=True),
            mock.patch.object(wc.os, "kill", side_effect=stop_process) as kill,
            mock.patch.object(wc.time, "sleep", side_effect=suspend),
            redirect_stdout(buf),
        ):
            wc.watch(cfg_path=str(DEFAULT_CONFIG), colour=False)
        kill.assert_called_once()
        self.assertTrue(buf.getvalue().startswith(enter))
        self.assertTrue(buf.getvalue().endswith(leave + enter + leave))
        self.assertIs(signal.getsignal(signum), original_handler)

    def test_watch_restores_terminal_on_error(self):
        buf = io.StringIO()
        with (
            mock.patch.object(buf, "isatty", return_value=True),
            mock.patch.object(wc, "load_config", side_effect=RuntimeError("render failed")),
            redirect_stdout(buf),
            self.assertRaisesRegex(RuntimeError, "render failed"),
        ):
            wc.watch()
        self.assertEqual(buf.getvalue(), "\x1b[?1049h\x1b[?25l\x1b[0m\x1b[?1049l\x1b[?25h")

    def test_watch_redirected_output_has_no_terminal_escapes(self):
        buf = io.StringIO()
        with (
            mock.patch.object(wc.time, "sleep", side_effect=KeyboardInterrupt),
            redirect_stdout(buf),
        ):
            wc.watch(cfg_path=str(DEFAULT_CONFIG))
        out = buf.getvalue()
        self.assertTrue(out.startswith("World Clock\n"))
        self.assertIn("Bangalore", out)
        self.assertNotIn("\x1b", out)

    def test_watch_responsive_columns(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        cfg = dict(wc.DEFAULTS)

        # Wide terminal (80 cols): includes day and UTC offset
        wide = wc._render_watch_frame(noon, cfg, colour=False, cols=80)
        self.assertIn("UTC+05:30", wide[1])
        self.assertIn("Thu 24 Dec", wide[1])

        # Narrow 34-column split: keeps day, drops UTC offset so rows do not wrap
        narrow = wc._render_watch_frame(noon, cfg, colour=False, cols=34)
        self.assertIn("Thu 24 Dec", narrow[1])
        self.assertNotIn("UTC+05:30", narrow[1])
        for row in narrow:
            self.assertLessEqual(len(row), 34)

        # Very narrow 20-column split: keeps label and time only
        tiny = wc._render_watch_frame(noon, cfg, colour=False, cols=20)
        self.assertNotIn("Thu 24 Dec", tiny[1])
        self.assertIn("Bangalore 17:30", tiny[1])
        for row in tiny:
            self.assertLessEqual(len(row), 20)

        # Very narrow 16-column plain split: exact-width rows must not get \x1b[K
        # (on deferred-wrap terminals, \x1b[K in the last column erases the final digit)
        exact = wc._render_watch_frame(noon, cfg, colour=False, cols=16)
        self.assertEqual(len(exact[1]), 16)
        screen = wc._format_watch_screen(exact, cols=16)
        self.assertIn("World Clock\x1b[K\n", screen)
        self.assertIn(" Bangalore 17:30\n", screen)
        self.assertNotIn(" Bangalore 17:30\x1b[K", screen)

        # Wrapped row ending mid-line (16 chars in 10-col pane -> 6 chars on line 2)
        # MUST still get \x1b[K to clear stale text on the wrapped line
        wrapped_screen = wc._format_watch_screen(exact, cols=10)
        self.assertIn(" Bangalore 17:30\x1b[K\n", wrapped_screen)

    def test_watch_unicode_display_width(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        # Combining mark: "Sa\u0303o" has len 4 but display width 3
        comb_cfg = {
            **wc.DEFAULTS,
            "zones": [{"zone": "America/Sao_Paulo", "label": "Sa\u0303o"}],
        }
        # base_width = 1 + 3 + 1 + 5 = 10; + 2 + 10 (day) = 22 -> exact fit at 22 cols
        rows_comb = wc._render_watch_frame(noon, comb_cfg, colour=False, cols=22)
        self.assertIn("Thu 24 Dec", rows_comb[1])
        self.assertEqual(wc._display_width(rows_comb[1]), 22)

        # Zero-width variation selector (category Mn, combining class 0) must have width 0
        self.assertEqual(wc._display_width("A\ufe0f"), 1)

        # Double-width CJK: "東京東京東京" has len 6 but display width 12
        cjk_cfg = {
            **wc.DEFAULTS,
            "zones": [{"zone": "Asia/Tokyo", "label": "東京東京東京"}],
        }
        # base_width = 1 + 12 + 1 + 5 = 19; + 2 + 10 (day) = 31; at 28 cols day must be omitted
        rows_cjk = wc._render_watch_frame(noon, cjk_cfg, colour=False, cols=28)
        self.assertNotIn("Thu 24 Dec", rows_cjk[1])
        self.assertLess(wc._display_width(rows_cjk[1]), 28)

    def test_watch_rejects_invalid_intervals(self):
        for bad in (0, -1, float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                wc.watch(bad)

    def test_cli_subprocess_modes_and_overrides(self):
        def run(*args, env_extra=None):
            env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
            if env_extra:
                env.update(env_extra)
            return subprocess.run(
                [sys.executable, str(SCRIPT), *args],
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )

        res_ver = run("--version")
        self.assertEqual(res_ver.returncode, 0)
        self.assertIn(wc.VERSION, res_ver.stdout)

        res_json = run("--json", "--theme", "light", "--12h", "--seconds", "--zone", "Asia/Tokyo=Tokyo")
        self.assertEqual(res_json.returncode, 0, res_json.stderr)
        data = json.loads(res_json.stdout)
        self.assertEqual(data["theme"], "light")
        self.assertIn("utc", data)
        self.assertEqual(len(data["clocks"]), 1)
        self.assertEqual(data["clocks"][0]["label"], "Tokyo")
        self.assertRegex(data["clocks"][0]["time"], r"^\d{2}:\d{2}:\d{2} (AM|PM)$")

        res_check = run("--check-config", "--config", str(DEFAULT_CONFIG))
        self.assertEqual(res_check.returncode, 0, res_check.stderr)
        self.assertIn("OK:", res_check.stdout)

        for bad_interval in ("nan", "inf", "-2", "0", "abc"):
            res_bad = run("--watch", bad_interval)
            self.assertNotEqual(res_bad.returncode, 0, f"expected failure for --watch {bad_interval}")

        res_conflict = run("--tmux", "--json")
        self.assertNotEqual(res_conflict.returncode, 0)

        res_bad_zone = run("--zone", "Not/A_Zone")
        self.assertNotEqual(res_bad_zone.returncode, 0)


if __name__ == "__main__":
    unittest.main()
