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
        self.assertGreaterEqual(len(self.cases), 14)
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

    @unittest.skipUnless(os.name == "posix", "Uses a shell script as a stand-in")
    def test_codex_runner_with_a_stand_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            tool = folder / "codex"
            tool.write_text('#!/bin/sh\nwhile [ $# -gt 1 ]; do\n'
                            '[ "$1" = "--output-last-message" ] && printf "%s" "$ANSWER" > "$2"\nshift\ndone\n')
            tool.chmod(0o755)
            path = f"{folder}{os.pathsep}{os.environ['PATH']}"
            for answer, code in (("Brier score 0.39", 0), ("No idea", 1), ("", 1)):
                argv = ["run.py", "codex", "--runs", "1", "--case", "surprise-scores-and-traces",
                        "--output", str(folder / "out")]
                with patch.dict(os.environ, PATH=path, ANSWER=answer), patch.object(sys, "argv", argv), \
                        contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(run.main(), code)
                result, = json.loads((folder / "out/codex.json").read_text())
                self.assertEqual(result["completed"], bool(answer))


class Evidence(unittest.TestCase):
    def test_published_simulation_matches_the_code(self):
        self.assertIn(simulate_census.table(), (ROOT / "evals/README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
