"""Run the behavior cases against a clean copy of the plugin.

claude: uses `claude plugin eval`, which runs each case with and without the plugin.
codex:  runs prompts through `codex exec` with and without the skills, and applies the pattern checks only.
Both call a model through your own signed-in account and count against its usage.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatch
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/pm-unknown-unknowns"
CASES = ROOT / "evals/cases"
SKILLS = sorted(p.name for p in (PLUGIN / "skills").iterdir())


def parse(path):
    """Read the flat front matter used by these case files."""
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    fields = {}
    for line in header.splitlines():
        key, value = line.split(": ", 1)
        if len(value) > 1 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        fields[key] = value
    return fields, body.strip()


def load():
    cases = []
    for prompt in sorted(CASES.glob("*/prompt.md")):
        fields, body = parse(prompt)
        graders = {g.stem: parse(g) for g in sorted((prompt.parent / "graders").glob("*.md"))}
        cases.append((prompt.parent.name, fields, body, graders))
    return cases


def grade(fields, text):
    flags = re.I if "i" in fields.get("flags", "") else 0
    found = re.search(fields["pattern"], text, flags) is not None
    return found != (fields.get("match") == "not_contains")


def claude(args):
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / PLUGIN.name
        shutil.copytree(PLUGIN, copy)
        shutil.copytree(CASES, copy / "evals")
        args.output.mkdir(parents=True, exist_ok=True)
        command = ["claude", "plugin", "eval", str(copy), "--trust-plugin", "--no-publish",
                   "--ablation", "with-without", "--runs", str(args.runs), "--threshold", str(args.threshold),
                   "--max-cost-usd", str(args.max_cost_usd), "--concurrency", str(args.concurrency), "--output-dir", str(args.output.resolve())]
        for flag in ("model", "judge_model", "case"):
            if getattr(args, flag):
                command += ["--" + flag.replace("_", "-"), getattr(args, flag)]
        return subprocess.run(command, cwd=tmp).returncode


def ask(job):
    """Run one prompt in an empty folder that holds the skills in one arm and nothing in the other."""
    name, prompt, checks, run, arm, model = job
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        if arm == "with":
            shutil.copytree(PLUGIN / "skills", work / ".agents/skills")
        last = Path(tmp) / "last.txt"
        command = ["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral",
                   "--ignore-user-config", "--json", "--cd", str(work), "--output-last-message", str(last)]
        if model:
            command += ["--model", model]
        done = subprocess.run([*command, prompt], stdin=subprocess.DEVNULL, capture_output=True, text=True)
        text = last.read_text(encoding="utf-8") if last.exists() else ""
    ok = done.returncode == 0 and bool(text)
    return {"case": name, "run": run, "arm": arm, "completed": ok,
            "read": sorted({s for s in SKILLS if re.search(rf"{s}[/\\\\]+SKILL\.md", done.stdout)}),
            "checks": {k: ok and grade(f, text) for k, f in checks.items()}}


def codex(args):
    """Both arms start without user configuration, which hides an installed plugin but not a copied skill."""
    jobs = [(name, prompt, checks, run + 1, arm, args.model)
            for name, _, prompt, graders in load() if not args.case or fnmatch(name, args.case)
            if (checks := {k: f for k, (f, _) in graders.items() if f["type"] == "regex"})
            for run in range(args.runs) for arm in ("with", "without")]
    args.output.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.concurrency) as pool:
        results = list(pool.map(ask, jobs))
    (args.output / "codex.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    # A copy installed for this user can still reach the empty folder. Leave those runs out of the baseline.
    leaked = [r for r in results if r["arm"] == "without" and r["read"]]

    def share(name, arm):
        marks = [ok for r in results if r["case"] == name and r["arm"] == arm and r not in leaked
                 for ok in r["checks"].values()]
        return f"{sum(marks) / len(marks):.2f}" if marks else "none"

    print("Pattern checks passed, with the skills and without")
    for name in dict.fromkeys(job[0] for job in jobs):
        print(f"{name}: {share(name, 'with')} {share(name, 'without')}")
    if leaked:
        print(f"{len(leaked)} runs without the skills read an installed copy and were left out")
    failed = [r for r in results if not r["completed"]]
    print(f"{len(results) - len(failed)} of {len(results)} runs completed")
    return 0 if results and not failed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("host", choices=("claude", "codex", "list"))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--case", help="case name or pattern, such as fresh-*")
    parser.add_argument("--model")
    parser.add_argument("--judge-model")
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--max-cost-usd", type=float, default=10)
    parser.add_argument("--concurrency", type=int, default=1, help="1 to 8")
    parser.add_argument("--output", type=Path, default=ROOT / "evals/results/latest")
    args = parser.parse_args()
    if args.host == "list":
        for name, fields, _, graders in load():
            print(f"{name}: {fields['description']} [{', '.join(graders)}]")
        return 0
    if shutil.which(args.host) is None:
        parser.error(f"Install and sign in to {args.host} first")
    return {"claude": claude, "codex": codex}[args.host](args)


if __name__ == "__main__":
    sys.exit(main())
