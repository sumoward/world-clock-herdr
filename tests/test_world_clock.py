import importlib.util, pathlib, unittest
from datetime import datetime
from zoneinfo import ZoneInfo
src = pathlib.Path(__file__).parent.parent / "world-clock"
spec = importlib.util.spec_from_loader("wc", loader=None)
wc = importlib.util.module_from_spec(spec)
exec(compile(src.read_text(), str(src), "exec"), wc.__dict__)

class TestHerdrClock(unittest.TestCase):
    def test_plain_line(self):
        noon = datetime(2026, 12, 24, 12, tzinfo=ZoneInfo("UTC"))
        self.assertEqual(wc.line(now=noon, cfg=dict(wc.DEFAULTS), colour=False),
            "Bangalore 17:30  ·  Dublin 12:00  ·  New York 07:00")
    def test_themes(self):
        for theme in ("light", "dark"):
            cfg = {**wc.DEFAULTS, "theme": theme}
            self.assertEqual(wc.resolve_theme(cfg), theme)
            self.assertIn("\x1b[", wc.line(cfg=cfg))
if __name__ == "__main__":
    unittest.main()
