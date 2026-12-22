"""Run the behavior cases against a clean copy of the plugin.

claude: uses `claude plugin eval`, which runs each case with and without the plugin.
codex:  runs each prompt with `codex exec` and applies the regex checks only.
Both call a model through your own signed-in account and count against its usage.
"""
import argparse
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


def codex(args):
    """The plugin must already be installed for this host. No baseline arm and no judge."""
    results = []
    for name, _, prompt, graders in load():
        if args.case and args.case != name:
            continue
        checks = {k: f for k, (f, _) in graders.items() if f["type"] == "regex"}
        if not checks:
            continue
        for run in range(args.runs):
            with tempfile.TemporaryDirectory() as tmp:
                last = Path(tmp) / "last.txt"
                command = ["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check",
                           "--cd", tmp, "--output-last-message", str(last)]
                if args.model:
                    command += ["--model", args.model]
                done = subprocess.run([*command, prompt], stdin=subprocess.DEVNULL, capture_output=True, text=True)
                text = last.read_text(encoding="utf-8") if last.exists() else ""
            ok = done.returncode == 0 and bool(text)
            passed = {k: ok and grade(f, text) for k, f in checks.items()}
            results.append({"case": name, "run": run + 1, "completed": ok, "checks": passed})
            print(name, run + 1, passed if ok else "did not complete")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "codex.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0 if results and all(all(r["checks"].values()) for r in results) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("host", choices=("claude", "codex", "list"))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--case")
    parser.add_argument("--model")
    parser.add_argument("--judge-model")
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--max-cost-usd", type=float, default=10)
    parser.add_argument("--concurrency", type=int, default=1, help="claude only, 1 to 8")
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
