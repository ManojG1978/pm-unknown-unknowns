"""Exercise the tripwire script, including attempts to move a level after the result."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins/pm-unknown-unknowns/skills/decision-tripwires"
TOOL = SKILL / "scripts/tripwires.py"
CASE = ROOT / "examples/tripwires"

spec = importlib.util.spec_from_file_location("tripwires", TOOL)
tripwires = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tripwires)


def example(name):
    return json.loads((CASE / name).read_text(encoding="utf-8"))


class Tripwires(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.data = example("pricing.json")
        self.wire = self.data["tripwires"][0]

    def save(self, name, data):
        path = self.folder / name
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        return path

    def run_tool(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", TOOL, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout if ok else result.stderr

    def analyze(self, *others):
        tripwires.validate(self.data)
        return tripwires.analyze([self.data, *others])

    def test_published_example(self):
        out = self.run_tool(*(CASE / f"{n}.json" for n in ("pricing", "export", "invoices", "permissions")),
                            "--previous", CASE / "pricing-before.json",
                            "--reviews", ROOT / "examples/blind-spots/after.json")
        for line in ("1 fired with no recorded response. 2 other decisions rest on a belief in doubt. "
                     "1 reading is overdue.", "about 12 days away. Acting takes 5.",
                     "- Retire the old export (Reporting product manager)", "- New invoice layout (Billing product manager)",
                     "4 past surprises: 1 raised, 1 held, 1 unread, 1 unfound."):
            self.assertIn(line, out)
        self.assertNotIn("- Stricter defaults (", out)

    def test_break_point_matches_the_pricing_arithmetic(self):
        gain = 140 * 40 - 100 * 50
        self.assertEqual(self.wire["breaks_at"], gain / (50 - 40))

    def test_states(self):
        def state(values, **changes):
            wire = dict(self.wire, readings=[{"date": f"2026-09-{7 + i:02}", "value": v, "source": "x"}
                                             for i, v in enumerate(values)], **changes)
            return tripwires.state(wire, tripwires.date(2026, 9, 21))
        self.assertEqual(state([]), "waiting")
        self.assertEqual(state([29.9]), "quiet")
        self.assertEqual(state([30]), "fired")
        self.assertEqual(state([60]), "broken")
        self.assertEqual(state([5], next_read="2026-09-20"), "unread")
        self.assertEqual(state([5], next_read="2026-09-21"), "quiet")
        fall = {"direction": "fall", "level": 60, "breaks_at": 40}
        self.assertEqual([state([v], **fall) for v in (61, 60, 40)], ["quiet", "fired", "broken"])

    def test_a_better_reading_does_not_clear_a_fired_tripwire(self):
        self.data["as_of"] = "2026-09-28"
        self.wire["readings"].append({"date": "2026-09-28", "value": 12, "source": "Corrected report"})
        result = self.analyze()
        self.assertEqual(result["wires"][0]["state"], "fired")
        self.assertIn("1 fired", tripwires.headline(result))
        self.wire["response"] = "Pricing lead paused the offer on 22 September. Decision log, entry 14."
        self.assertNotIn("fired", tripwires.headline(self.analyze()))

    def test_warning_time(self):
        self.assertEqual(self.analyze()["wires"][0]["pace"], {"left": 12, "notice": 15})
        self.wire["days_to_act"] = 13
        self.assertIn("Too late to act in time", tripwires.note(self.analyze()["wires"][0]))
        self.wire["readings"] = self.wire["readings"][:2]
        self.wire["days_to_act"] = 16
        self.assertIn("Level set too late", tripwires.note(self.analyze()["wires"][0]))
        self.wire["readings"][1]["value"] = 8
        self.assertIsNone(self.analyze()["wires"][0]["pace"])
        self.wire["readings"] = []
        self.assertEqual(tripwires.note(self.analyze()["wires"][0]), "")

    def test_days_left_count_from_the_newest_plan(self):
        later = dict(example("invoices.json"), as_of="2026-10-05")
        entry = self.analyze(later)["wires"][0]
        self.assertEqual(entry["pace"]["left"], -2)
        self.assertIn("already passed", tripwires.note(entry))

    def test_levels_cannot_move_after_the_result(self):
        for key, value in (("level", 45), ("breaks_at", 90), ("signal", "Net switches"), ("days_to_act", 1)):
            data = copy.deepcopy(self.data)
            data["tripwires"][0][key] = value
            out = self.run_tool(self.save("new.json", data), "--previous", CASE / "pricing-before.json", ok=False)
            self.assertIn(f"T1 {key} moved after it was agreed", out)

    def test_history_persists(self):
        def refuse(change, text):
            old, new = copy.deepcopy(self.data), copy.deepcopy(self.data)
            old["beliefs"][0]["standing"] = new["beliefs"][0]["standing"] = "failed"
            old["tripwires"][0]["response"] = new["tripwires"][0]["response"] = "Paused"
            tripwires.compare(old, new)
            change(new)
            with self.assertRaisesRegex(ValueError, text):
                tripwires.compare(old, new)
        refuse(lambda d: d["tripwires"].pop(), "T1 removed")
        refuse(lambda d: d["beliefs"].pop(), "new-buyers removed")
        refuse(lambda d: d["beliefs"][0].update(belief="Most customers stay"), "reworded")
        refuse(lambda d: d["beliefs"][0].update(standing="holds"), "cannot stop being failed")
        refuse(lambda d: d["tripwires"][0]["readings"][0].update(value=1), "reading rewritten")
        refuse(lambda d: d["tripwires"][0].update(response=""), "response rewritten")
        refuse(lambda d: d.update(as_of="2026-09-01"), "backwards")
        refuse(lambda d: d.update(decision="Something else"), "Decision changed")
        self.run_tool(CASE / "export.json", "--previous", CASE / "pricing-before.json", ok=False)

    def test_failed_belief_reaches_active_plans_only(self):
        export, invoices, failed = (example(f"{n}.json") for n in ("export", "invoices", "permissions"))
        def exposed(*plans):
            return [p["title"] for b in tripwires.analyze(plans)["beliefs"] for p in b["exposed"]]
        self.assertEqual(exposed(export, invoices), [])
        self.assertEqual(exposed(export, invoices, failed), ["Retire the old export", "New invoice layout"])
        invoices["status"] = "ended"
        self.assertEqual(exposed(export, invoices, failed), ["Retire the old export"])
        invoices["status"] = "active"
        failed["beliefs"][0]["standing"] = "untested"
        export["tripwires"][0]["readings"] = [{"date": "2026-09-14", "value": 55, "source": "Notice report"}]
        self.assertEqual(exposed(export, invoices, failed), ["New invoice layout"])

    def test_same_belief_needs_the_same_words(self):
        other = example("invoices.json")
        other["beliefs"][0]["belief"] = "Admins read email"
        out = self.run_tool(CASE / "export.json", self.save("other.json", other), ok=False)
        self.assertIn("worded differently", out)
        self.assertIn("Two plans are titled", self.run_tool(CASE / "export.json", CASE / "export.json", ok=False))

    def test_invalid_input(self):
        def refuse(target, **values):
            data = copy.deepcopy(self.data)
            target(data).update(values)
            self.run_tool(self.save("bad.json", data), ok=False)
        for values in ({"as_of": "2026-02-30"}, {"as_of": 5}, {"status": "paused"}, {"beliefs": []},
                       {"tripwires": {}}, {"title": " "}, {"extra": "x"}):
            refuse(lambda d: d, **values)
        for values in ({"level": 60}, {"level": 61}, {"direction": "fall"}, {"direction": "up"}, {"level": True},
                       {"level": "30"}, {"level": float("nan")}, {"breaks_at": float("inf")}, {"days_to_act": 1.5},
                       {"days_to_act": -1}, {"belief": "none"}, {"next_read": "2026-09-20"}, {"readings": "36"},
                       {"response": None}, {"reader": ""}, {"id": "T 1"}):
            refuse(lambda d: d["tripwires"][0], **values)
        for values in ({"date": "2026-09-22"}, {"date": "2026-09-14"}, {"value": "36"}, {"source": ""}):
            refuse(lambda d: d["tripwires"][0]["readings"][2], **values)
        refuse(lambda d: d["beliefs"][0], standing="maybe")
        quiet = example("pricing-before.json")
        quiet["tripwires"][0]["response"] = "Paused"
        self.assertIn("never fired", self.run_tool(self.save("quiet.json", quiet), ok=False))
        self.run_tool(self.save("twice.json", '{"title": "a", "title": "b"}'), ok=False)
        self.run_tool(CASE / "pricing.json", "--reviews", CASE / "export.json", ok=False)

    def test_page_is_escaped_offline_and_never_replaced(self):
        for target in (self.data, self.data["beliefs"][0], self.wire):
            for key in ("title", "owner", "belief", "signal", "action", "source"):
                if target.get(key) and not (target is self.wire and key == "belief"):
                    target[key] += "<script>alert(1)</script>"
        page, source = self.folder / "page.html", self.save("in.json", self.data)
        self.run_tool(source, "--output", page)
        html = page.read_text(encoding="utf-8")
        self.assertNotIn("<script", html)
        self.assertNotRegex(html, r"https?://")
        self.assertIn("default-src 'none'", html)
        self.run_tool(source, "--output", page, ok=False)
        self.assertEqual(html, page.read_text(encoding="utf-8"))

    def test_reference_example_is_valid(self):
        text = (SKILL / "references/plan.md").read_text(encoding="utf-8")
        tripwires.validate(json.loads(text.split("```json\n")[1].split("```")[0]))


if __name__ == "__main__":
    unittest.main()
