import importlib.util, os, pathlib, tempfile, unittest
from datetime import datetime
from zoneinfo import ZoneInfo

src = pathlib.Path(__file__).parent.parent / "world-clock"
spec = importlib.util.spec_from_loader("wc", loader=None)
wc = importlib.util.module_from_spec(spec)
exec(compile(src.read_text(), str(src), "exec"), wc.__dict__)


class TestHerdrClock(unittest.TestCase):
    def test_plain_line(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=ZoneInfo("UTC"))
        self.assertEqual(
            wc.line(now=noon, cfg=dict(wc.DEFAULTS), colour=False),
            "Bangalore 17:30  ·  Dublin 12:00  ·  New York 07:00",
        )

    def test_themes_ansi_and_tmux(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=ZoneInfo("UTC"))
        prev = os.environ.pop("NO_COLOR", None)
        try:
            for theme in ("light", "dark"):
                cfg = {**wc.DEFAULTS, "theme": theme}
                self.assertEqual(wc.resolve_theme(cfg), theme)
                self.assertIn("\x1b[", wc.line(now=noon, cfg=cfg))
                tmux_out = wc.line(now=noon, cfg=cfg, fmt="tmux")
                self.assertIn("#[bg=", tmux_out)
                self.assertNotIn("\x1b[", tmux_out)
        finally:
            if prev is not None:
                os.environ["NO_COLOR"] = prev

    def test_no_color_env(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=ZoneInfo("UTC"))
        prev = os.environ.get("NO_COLOR")
        os.environ["NO_COLOR"] = "1"
        try:
            out = wc.line(now=noon, cfg=dict(wc.DEFAULTS), colour=True)
            self.assertNotIn("\x1b[", out)
        finally:
            if prev is None:
                os.environ.pop("NO_COLOR", None)
            else:
                os.environ["NO_COLOR"] = prev

    def test_load_config_malformed_and_empty_zone(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "config.json")
            for payload in ("[]", "null", '{"zones": 123}', '{"zones": [{"zone": ""}]}'):
                with open(p, "w") as f:
                    f.write(payload)
                cfg = wc.load_config(p)
                self.assertEqual(len(cfg["zones"]), 3)
                self.assertIsNot(cfg["zones"], wc.DEFAULTS["zones"])


if __name__ == "__main__":
    unittest.main()
