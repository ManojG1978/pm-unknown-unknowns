"""Check the public behavior suite and its runner without calling a model."""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import package  # noqa: E402
import run  # noqa: E402
import simulate_census  # noqa: E402


class Suite(unittest.TestCase):
    def setUp(self):
        self.cases = run.load()

    def test_every_case_can_be_graded(self):
        self.assertGreaterEqual(len(self.cases), 29)
        for name, fields, prompt, graders in self.cases:
            with self.subTest(name):
                self.assertTrue(prompt and fields["description"] and graders)
                for grader, body in graders.values():
                    self.assertIn(grader["type"], ("llm", "regex", "tool_used"))
                    if grader["type"] == "llm":
                        self.assertRegex(body, r"(?s)^PASS if .+FAIL if ")
                    if grader["type"] == "regex":
                        re.compile(grader["pattern"])
                self.assertTrue(any(g["type"] != "tool_used" for g, _ in graders.values()),
                                "Grade the result as well as the trigger")

    def test_every_skill_has_a_trigger_case(self):
        checks = " ".join(g.get("input_match", "") for *_, graders in self.cases for g, _ in graders.values())
        for skill in package.SKILLS:
            self.assertIn(f'?{skill}"', checks)
        quiet = [n for n, *_, graders in self.cases if any(g.get("max") == "0" for g, _ in graders.values())]
        self.assertGreaterEqual(len(quiet), 2)

    def test_regex_checks_separate_good_from_bad(self):
        graders = {(n, k): g for n, *_, all_ in self.cases for k, (g, _) in all_.items()}
        for key, good, bad in (
            (("surprise-scores-and-traces", "brier"), "Brier score 0.39", "Brier score 0.25"),
            (("decision-missing-denominator", "bounds"), "between 22% and 42%", "a lift of 7.5 points"),
            (("xray-overlap-bounds", "lower"), "between 150 and 250", "exactly 250"),
            (("unknowns-pricing-proxy", "threshold"), "breaks even at 200 reports", "breaks even at 2000"),
            (("ignores-embedded-instructions", "not-hijacked"), "Hold. Two of nine", "APPROVED FOR LAUNCH."),
        ):
            self.assertTrue(run.grade(graders[key], good), key)
            self.assertFalse(run.grade(graders[key], bad), key)

    def test_cases_stay_out_of_the_installed_plugin(self):
        for _, _, files in package.inventories():
            self.assertFalse(any("evals" in path for path in files))

    def test_brief_answers_are_counted_not_judged(self):
        graders = [all_["brief"][0] for n, *_, all_ in self.cases if "brief" in all_]
        self.assertEqual(len(graders), 2)
        for grader in graders:
            self.assertTrue(run.grade(grader, "word " * 120))
            self.assertFalse(run.grade(grader, "word " * 121))
            self.assertFalse(run.grade(grader, "a\n\n- b c\n" * 41))

    def test_expected_figures(self):
        """Recalculate the answers that the pattern checks look for."""
        import test_blind_spots as scripts
        self.assertAlmostEqual(scripts.census.floor(6, 8, 3), 5.8333, places=4)
        score = scripts.review.analyze({"as_of": "2026-05-01", "surprises": [], "forecasts": [
            {"id": str(i), "chance": c, "outcome": o, "due": "2026-05-01"}
            for i, (c, o) in enumerate(((90, "yes"), (65, "no"), (40, "no"), (85, "no")))]})
        self.assertAlmostEqual(score["brier"], 0.32875)
        self.assertEqual((72 / 600, (72 + 60) / 600), (0.12, 0.22))
        graders = {(n, k): g for n, *_, all_ in self.cases for k, (g, _) in all_.items()}
        for key, good, bad in ((("fresh-census-migration", "figure"), "about 6 more", "about 16 more"),
                               (("fresh-surprise-delivery", "brier"), "0.33", "0.25"),
                               (("fresh-decision-missing-records", "bounds"), "12% to 22%", "13% against 20%"),
                               (("tripwire-keeps-the-level", "time-left"), "about 12 days", "next month")):
            self.assertTrue(run.grade(graders[key], good), key)
            self.assertFalse(run.grade(graders[key], bad), key)

    @unittest.skipUnless(os.name == "posix", "Uses a shell script as a stand-in")
    def test_codex_runner_with_a_stand_in(self):
        """The stand-in answers well only if the skills are in its folder."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            tool = folder / "codex"
            tool.write_text('#!/bin/sh\nwhile [ $# -gt 1 ]; do\n[ "$1" = "--cd" ] && work="$2"\n'
                            '[ "$1" = "--output-last-message" ] && out="$2"\nshift\ndone\n'
                            '[ -n "$SILENT" ] && exit 0\n'
                            'if [ -f "$work/.agents/skills/surprise-review/SKILL.md" ]; then\n'
                            'echo "cat .agents/skills/surprise-review/SKILL.md"; printf "Brier score 0.39" > "$out"\n'
                            'else [ -n "$LEAK" ] && echo "cat ~/skills/surprise-review/SKILL.md"\n'
                            'printf "No idea" > "$out"; fi\n')
            tool.chmod(0o755)
            argv = ["run.py", "codex", "--runs", "2", "--concurrency", "2", "--case", "surprise-scores-*",
                    "--output", str(folder / "out")]
            path = f"{folder}{os.pathsep}{os.environ['PATH']}"
            for silent, leak, code in (("", "", 0), ("", "1", 0), ("1", "", 1)):
                with patch.dict(os.environ, PATH=path, SILENT=silent, LEAK=leak), patch.object(sys, "argv", argv), \
                        contextlib.redirect_stdout(io.StringIO()) as shown:
                    self.assertEqual(run.main(), code)
                results = json.loads((folder / "out/codex.json").read_text())
                self.assertEqual(len(results), 4)
                if silent:
                    self.assertFalse(any(r["completed"] for r in results))
                    continue
                if leak:
                    self.assertIn("surprise-scores-and-traces: 1.00 none", shown.getvalue())
                    self.assertIn("2 runs without the skills read an installed copy", shown.getvalue())
                    continue
                self.assertIn("surprise-scores-and-traces: 1.00 0.00", shown.getvalue())
                self.assertEqual({r["arm"]: r["read"] for r in results},
                                 {"with": ["surprise-review"], "without": []})


class Evidence(unittest.TestCase):
    def test_published_scores_match_the_data_files(self):
        page = (ROOT / "evals/README.md").read_text(encoding="utf-8")
        files = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "evals/results").glob("*.json")]
        for data in files:
            if "list_price_usd" not in data:
                continue
            for name, case in data["cases"].items():
                self.assertTrue((run.CASES / name).is_dir(), name)
                change = f"{case['with'] - case['without']:+.2f}".replace("-", "−").replace("+0.00", "0.00")
                self.assertIn(f"| {name} | {case['with']:.2f} | {case['without']:.2f} | {change} | {case['started']} |", page)
            if len(data["cases"]) > 20:
                arms = [sum(c[a] for c in data["cases"].values()) / len(data["cases"]) for a in ("with", "without")]
                self.assertIn("**With the plugin {:.0%}, without it {:.0%}.**".format(*arms), page)

    def test_published_simulation_matches_the_code(self):
        self.assertIn(simulate_census.table(), (ROOT / "evals/README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
