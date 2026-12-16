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

    def render(self, valid=False, compare=True):
        source = self.output.with_suffix(".json")
        source.write_text(json.dumps(self.data), encoding="utf-8")
        cmd = [sys.executable, TOOL, source, self.output]
        if compare:
            cmd.extend(["--previous", CASE / "register.json"])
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
        self.render(True, False)
        page = self.output.read_text(encoding="utf-8")
        self.assertIn("&lt;b&gt;example&lt;/b&gt;", page)
        self.assertIn("<strong>2</strong>overdue", page)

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
