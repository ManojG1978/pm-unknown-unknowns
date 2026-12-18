"""Exercise the public case and invalid updates using only the standard library."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "plugins/pm-unknown-unknowns/skills/discovery-workbench/scripts/render.py"
CASE = ROOT / "examples/contract-review"


class Workbench(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name) / "demo.html"
        self.data = json.loads((CASE / "next.json").read_text(encoding="utf-8"))
        self.items = self.data["findings"]

    def render(self, valid=False, compare=True, previous="register.json"):
        source = self.output.with_suffix(".json")
        source.write_text(json.dumps(self.data), encoding="utf-8")
        cmd = [sys.executable, TOOL, source, self.output]
        if compare:
            cmd.extend(["--previous", CASE / previous])
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if valid else 2, result.stderr)

    def test_case_and_exclusive_output(self):
        self.render(True)
        original = self.output.read_bytes()
        self.assertIn(b"<strong>1</strong>changed", original)
        self.render()
        self.assertEqual(original, self.output.read_bytes())

    def test_escaped_and_overdue(self):
        self.data.update(title="<b>example</b>", as_of="2026-05-19")
        self.items[0]["history"][-1]["note"] = "<i>untrusted</i>"
        self.render(True, False)
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("&lt;b&gt;example&lt;/b&gt;", page)
        self.assertNotIn("<i>untrusted", page)
        self.assertIn("<strong>3</strong>overdue", page)
        self.assertNotIn("<option>updated</option>", page)

    def test_clock_only_update(self):
        self.data["as_of"] = "2026-05-18"
        self.render(True, previous="next.json")
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("0 overdue · 3 due today", page)
        self.assertIn("0 new · 0 updated", page)
        self.assertIn("<strong>1</strong>changed", page)

    def test_legacy_closure_does_not_expire(self):
        self.data["as_of"] = "2026-05-19"
        self.items[0]["history"][-1].pop("follow_up")
        self.render(True)
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("<strong>2</strong>overdue", page)
        self.assertLess(page.index("/ F3"), page.index("/ F1"))

    def test_agenda_and_snapshot_changes(self):
        self.data["as_of"] = "2026-05-18"
        self.items[1]["history"].pop()
        self.items.append(dict(self.items[2], id="F4"))
        self.render(True)
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("1 overdue · 3 due today", page)
        self.assertLess(page.index("/ F2"), page.index("/ F1"))
        self.assertIn("1 new · 2 updated", page)
        self.assertIn('data-tags="risk closed today follow-up updated changed"', page)
        self.assertIn('data-tags="risk queued today new pending"', page)
        self.assertIn("<strong>1</strong>changed", page)

    def test_invalid_follow_up(self):
        for index, value in [(0, "2026-05-11"), (0, "2026-02-30"),
                             (0, None), (1, "2026-05-20"), (2, "2026-05-20")]:
            with self.subTest(index=index, value=value):
                event = self.items[index]["history"][-1]
                original = event.copy()
                event["follow_up"] = value
                self.render()
                self.items[index]["history"][-1] = original

    def test_reopened_uses_new_review_only(self):
        self.data["as_of"] = "2026-05-19"
        history = self.items[0]["history"]
        history.append(dict(history[0], date="2026-05-18", review="2026-05-25",
                            note="Reopen to verify export changes"))
        self.render(True)
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("<strong>2</strong>overdue", page)
        self.assertIn("<strong>0</strong>changed", page)
        self.assertIn("Review 2026-05-25", page)
        self.assertNotIn("Follow-up 2026-05-18", page)

    def test_prediction(self):
        self.items[0]["test"] = "Different test"
        self.render()

    def test_history(self):
        self.items[0]["history"][0]["note"] = "Revised note"
        self.render()

    def test_removed(self):
        self.items.pop()
        self.render()

    def test_duplicate(self):
        self.items.append(self.items[0])
        self.render()

    def test_pending_closure(self):
        self.items[0]["history"][-1]["decision"] = "pending"
        self.render()

    def test_dates(self):
        self.data["as_of"] = "2026-05-10"
        self.render()

    def test_capacity(self):
        self.items.extend(dict(self.items[1], id=str(i)) for i in range(4))
        self.render(True)
        self.output = self.output.with_name("six.html")
        self.items.append(dict(self.items[1], id="extra"))
        self.render()
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
