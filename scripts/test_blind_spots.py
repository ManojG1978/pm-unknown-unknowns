"""Exercise the census and surprise review scripts, including attempts to mislead them."""
import copy
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/pm-unknown-unknowns/skills"
CASE = ROOT / "examples/blind-spots"
CENSUS = SKILLS / "blind-spot-census/scripts/census.py"
REVIEW = SKILLS / "surprise-review/scripts/review.py"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


census, review = load(CENSUS), load(REVIEW)


def example(name):
    return json.loads((CASE / name).read_text(encoding="utf-8"))


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def run_tool(self, tool, data, *extra, ok=True):
        source = self.folder / "input.json"
        source.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        result = subprocess.run([sys.executable, "-B", tool, source, *extra], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout if ok else result.stderr


class Census(Case):
    def setUp(self):
        super().setUp()
        self.data = example("census.json")

    def analyze(self):
        census.validate(self.data)
        return census.analyze(self.data)

    def test_published_example(self):
        result = self.analyze()
        self.assertEqual([result[k] for k in ("sources", "people", "observed", "once", "twice")],
                         [5, 4, 11, 6, 2])
        self.assertAlmostEqual(result["unseen"], 4.0)
        self.assertAlmostEqual(result["if_merged"], 1.2)
        self.assertEqual({a: n for a, n, _ in result["areas"]}["Service contracts"], 0)

    def test_ai_passes_are_one_voice(self):
        pooled = self.analyze()["unseen"]
        for source in self.data["sources"]:
            if source["kind"] == "ai":
                source["kind"] = "record"
        split = self.analyze()
        self.assertEqual(split["sources"], 7)
        self.assertAlmostEqual(split["unseen"], 12 / 7)
        self.assertLess(split["unseen"], pooled)

    def test_more_ai_passes_cannot_change_the_estimate(self):
        before = self.analyze()
        for i in range(20):
            self.data["sources"].append(dict(self.data["sources"][4], id=f"extra{i}"))
            self.data["concerns"][8]["named_by"].append(f"extra{i}")
        self.assertEqual(self.analyze()["unseen"], before["unseen"])

    def test_no_estimate_without_enough_separate_people(self):
        for source in self.data["sources"][2:4]:
            source["separate"] = False
        self.assertIsNotNone(self.analyze()["unseen"])
        self.data["sources"][1]["separate"] = False
        result = self.analyze()
        self.assertIsNone(result["unseen"])
        self.assertIn("three separate sources", result["reason"])
        for source in self.data["sources"][1:4]:
            source.update(separate=True, kind="record")
        self.assertIn("two people", self.analyze()["reason"])

    def test_different_ground_blocks_the_estimate(self):
        self.data["scope"].append("Billing")
        result = self.analyze()
        self.assertIsNone(result["unseen"])
        self.assertIn("No estimate", census.headline(result))

    def test_agreement_means_little_left(self):
        for item in self.data["concerns"]:
            if item["area"] in self.data["scope"]:
                item["named_by"] = ["PM", "SUP", "DIS", "TEC"]
        result = self.analyze()
        self.assertEqual(result["unseen"], 0)
        self.assertIsNone(result["if_merged"])
        self.assertIn("mostly agree", census.headline(result))

    def test_rejected_and_contaminated_entries_stay_out(self):
        before = self.analyze()["observed"]
        self.data["concerns"][0]["standing"] = "rejected"
        self.assertEqual(self.analyze()["observed"], before - 1)

    def test_page_is_escaped_offline_and_never_replaced(self):
        self.data["concerns"][0]["concern"] = "<script>alert(1)</script>"
        self.data["sources"][0]["role"] = '"><img src=x>'
        page = self.folder / "page.html"
        self.assertIn("Roughly 4 or more", self.run_tool(CENSUS, self.data, page))
        html = page.read_text(encoding="utf-8")
        self.assertNotIn("<script", html)
        self.assertNotIn("<img", html)
        self.assertNotRegex(html, r"https?://")
        self.assertIn("default-src 'none'", html)
        self.run_tool(CENSUS, example("census.json"), page, ok=False)
        self.assertEqual(html, page.read_text(encoding="utf-8"))

    def test_invalid_input(self):
        def change(path, value):
            def apply(data):
                for key in path[:-1]:
                    data = data[key]
                data[path[-1]] = value
            return apply
        for apply in (
            change(["as_of"], "2026-02-30"), change(["as_of"], 5), change(["areas"], []),
            change(["scope"], ["Unknown"]), change(["sources", 0, "separate"], "yes"),
            change(["sources", 0, "kind"], "persona"), change(["sources", 1, "id"], "PM"),
            change(["concerns", 0, "named_by"], ["nobody"]), change(["concerns", 0, "named_by"], []),
            change(["concerns", 0, "named_by"], ["FIN"]), change(["concerns", 0, "named_by"], ["PM", "PM"]),
            change(["concerns", 0, "standing"], "maybe"), change(["concerns", 0, "note"], " "),
            change(["concerns", 0, "id"], "C 1"), change(["sources"], {}), change(["extra"], "x"),
        ):
            data = example("census.json")
            apply(data)
            self.run_tool(CENSUS, data, ok=False)
        self.run_tool(CENSUS, '{"title": "a", "title": "b"}', ok=False)
        self.run_tool(CENSUS, "[]", ok=False)

    def test_estimate_runs_low_when_concerns_differ_in_visibility(self):
        """Simulated reviews with a known answer. See evals/simulate_census.py for the full table."""
        rng = random.Random(3)
        guess = truth = high = 0
        for _ in range(2000):
            counts = [sum(rng.random() < p for _ in range(5))
                      for p in (rng.betavariate(1, 3) for _ in range(25))]
            unseen = counts.count(0)
            estimate = census.floor(5, counts.count(1), counts.count(2))
            guess, truth, high = guess + estimate, truth + unseen, high + (round(estimate) > unseen)
        self.assertLess(guess, truth)
        self.assertGreater(guess, truth * 0.25)
        self.assertLess(high / 2000, 0.15)


class Review(Case):
    def setUp(self):
        super().setUp()
        self.data = example("after.json")
        self.before = example("before.json")

    def test_published_example(self):
        out = self.run_tool(REVIEW, self.data, "--previous", CASE / "before.json")
        self.assertIn("3 of 4 surprises had an earlier signal", out)
        result = review.analyze(self.data)
        self.assertAlmostEqual(result["brier"], 0.3925)
        self.assertAlmostEqual(result["expected"], 3.75)
        self.assertEqual((result["settled"], result["happened"], result["lag"]), (5, 2, 50))
        self.assertEqual([f["id"] for f in result["unexplained"]], ["P3"])
        self.assertIn("Too few", review.score(result))
        self.assertNotIn("No earlier snapshot", out)

    def test_known_scores(self):
        for chance, outcome, expected in ((50, "yes", 0.25), (50, "no", 0.25), (99, "yes", 0.0001),
                                          (99, "no", 0.9801)):
            data = copy.deepcopy(self.data)
            for item in data["forecasts"][:5]:
                item.update(chance=chance, outcome=outcome)
            result = review.analyze(data)
            self.assertAlmostEqual(result["brier"], expected)
            self.assertEqual(bool(result["misses"]), chance == 99 and outcome == "no")

    def test_open_and_void_are_not_scored(self):
        self.data["forecasts"][1].update(outcome="void")
        self.assertEqual(review.analyze(self.data)["settled"], 4)
        self.assertIsNone(review.analyze(self.before)["brier"])
        self.assertIn("No settled forecasts", self.run_tool(REVIEW, self.before))

    def test_calibration_waits_for_twenty(self):
        item = self.data["forecasts"][0]
        self.data["forecasts"] = [dict(item, id=f"N{i}") for i in range(20)]
        self.assertNotIn("Too few", review.score(review.analyze(self.data)))

    def test_history_cannot_be_improved_afterwards(self):
        def refuse(change):
            data = copy.deepcopy(self.data)
            change(data["forecasts"])
            return self.run_tool(REVIEW, data, "--previous", CASE / "before.json", ok=False)
        for key, value in (("chance", 30), ("claim", "Fewer than 10% call"), ("due", "2026-07-30"),
                           ("made", "2026-05-31"), ("by", "Operations lead")):
            self.assertIn("rewritten", refuse(lambda f: f[1].update({key: value})))
        self.assertIn("removed", refuse(lambda f: f.pop()))
        self.assertIn("dated before", refuse(lambda f: f.append(dict(f[0], id="P0", made="2026-05-20"))))

    def test_settled_results_and_surprises_persist(self):
        earlier = self.folder / "earlier.json"
        earlier.write_text(json.dumps(self.data), encoding="utf-8")
        later = copy.deepcopy(self.data)
        later["as_of"] = "2026-07-15"
        later["surprises"][3].update(origin="held", first_signal="2026-05-30")
        self.run_tool(REVIEW, later, "--previous", earlier)
        for group, key, value in (("forecasts", "outcome", "yes"), ("surprises", "noticed", "2026-06-01"),
                                  ("surprises", "what", "Nothing unusual")):
            data = copy.deepcopy(later)
            data[group][1][key] = value
            self.run_tool(REVIEW, data, "--previous", earlier, ok=False)

    def test_overdue_and_unverified_dates_are_flagged(self):
        self.data["as_of"] = "2026-08-01"
        out = self.run_tool(REVIEW, self.data)
        self.assertIn("P6 was due 2026-07-31 and is still open", out)
        self.assertIn("Forecast dates are as reported", out)

    def test_invalid_input(self):
        def refuse(group, index, **values):
            data = copy.deepcopy(self.data)
            data[group][index].update(values)
            self.run_tool(REVIEW, data, ok=False)
        for values in ({"chance": 0}, {"chance": 100}, {"chance": 75.5}, {"chance": True}, {"chance": "75"},
                       {"outcome": "maybe"}, {"settled": ""}, {"settled": "2026-06-01"},
                       {"settled": "2026-07-01"}, {"made": "2026-07-01"}, {"evidence": ""}, {"id": "none"}):
            refuse("forecasts", 0, **values)
        for values in ({"origin": "unknowable"}, {"first_signal": ""}, {"first_signal": "2026-06-17"},
                       {"forecast": "P9"}, {"effect": "bad"}, {"noticed": "2026-07-01"}, {"origin": "unfound"}):
            refuse("surprises", 0, **values)
        self.run_tool(REVIEW, dict(self.data, forecasts=[]), ok=False)

    def test_page_is_escaped_offline_and_never_replaced(self):
        self.data["surprises"][0]["what"] = "<script>alert(1)</script>"
        page = self.folder / "page.html"
        self.run_tool(REVIEW, self.data, page)
        html = page.read_text(encoding="utf-8")
        self.assertNotIn("<script", html)
        self.assertNotRegex(html, r"https?://")
        self.run_tool(REVIEW, self.data, page, ok=False)
        self.assertEqual(html, page.read_text(encoding="utf-8"))


class SharedVectors(unittest.TestCase):
    """The calculator server is checked against the same file."""

    def setUp(self):
        self.vectors = json.loads((ROOT / "server/tests/vectors.json").read_text(encoding="utf-8"))

    def test_census(self):
        for case in self.vectors["unseen"]:
            people, total = case["people"], case["sources"]
            sources = [{"id": f"s{i}", "kind": "person" if i < people else "record", "separate": True,
                        "covered": ["A"]} for i in range(total)]
            sizes = [1] * case["once"] + [2] * case["twice"] + [3] * case["more"]
            concerns = [{"id": f"c{i}", "area": "A", "standing": "open",
                         "named_by": [s["id"] for s in sources[:n]]} for i, n in enumerate(sizes)]
            result = census.analyze({"areas": ["A"], "scope": ["A"], "sources": sources, "concerns": concerns})
            for key in ("unseen", "if_merged"):
                if case[key] is None:
                    self.assertIsNone(result[key], case)
                else:
                    self.assertAlmostEqual(result[key], case[key], places=7)

    def test_scores(self):
        for case in self.vectors["forecasts"]:
            forecasts = [{"id": str(i), "chance": c, "outcome": "yes" if h else "no", "due": "2026-01-01"}
                         for i, (c, h) in enumerate(zip(case["chances"], case["happened"]))]
            result = review.analyze({"as_of": "2026-01-01", "forecasts": forecasts, "surprises": []})
            self.assertAlmostEqual(result["brier"], case["brier"])
            self.assertAlmostEqual(result["expected"], case["expected"])
            self.assertEqual(len(result["misses"]), case["misses"])


class Documents(unittest.TestCase):
    def test_reference_examples_are_valid(self):
        for module, path in ((census, "blind-spot-census/references/census.md"),
                             (review, "surprise-review/references/review.md")):
            text = (SKILLS / path).read_text(encoding="utf-8")
            module.validate(json.loads(text.split("```json\n")[1].split("```")[0]))


if __name__ == "__main__":
    unittest.main()
