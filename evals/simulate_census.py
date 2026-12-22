"""Check the census estimate against simulated reviews where the true answer is known.

Each concern gets a chance of being noticed. Reviewers then notice concerns at random.
The script knows how many nobody noticed and compares that with the estimate.
"""
import importlib.util
from pathlib import Path
import random

SCRIPT = (Path(__file__).resolve().parents[1]
          / "plugins/pm-unknown-unknowns/skills/blind-spot-census/scripts/census.py")
spec = importlib.util.spec_from_file_location("census", SCRIPT)
census = importlib.util.module_from_spec(spec)
spec.loader.exec_module(census)

TRIALS = 4000
CONCERNS = 25
WORLDS = (
    ("Every concern equally easy to notice (30%)", lambda rng: 0.3),
    ("Some concerns easy, many hard", lambda rng: rng.betavariate(1, 3)),
    ("As above, and 30% invisible to every reviewer",
     lambda rng: 0 if rng.random() < 0.3 else rng.betavariate(1, 3)),
)


def trial(rng, chance, reviewers):
    counts = [sum(rng.random() < p for _ in range(reviewers))
              for p in (chance(rng) for _ in range(CONCERNS))]
    return counts.count(0), census.floor(reviewers, counts.count(1), counts.count(2))


def table():
    rng = random.Random(20261222)
    lines = ["| Simulated situation | Reviewers | Truly unnamed | Average estimate | Estimate above the truth |",
             "|---|---:|---:|---:|---:|"]
    for label, chance in WORLDS:
        for reviewers in (3, 5, 8):
            runs = [trial(rng, chance, reviewers) for _ in range(TRIALS)]
            truth = sum(t for t, _ in runs) / TRIALS
            guess = sum(e for _, e in runs) / TRIALS
            above = sum(round(e) > t for t, e in runs) / TRIALS
            lines.append(f"| {label} | {reviewers} | {truth:.1f} | {guess:.1f} | {above:.0%} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
