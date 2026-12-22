# Check the plugin yourself

Three questions matter. Does the code do what it says? Is the method sound? Does an assistant give better answers with the skills than without? Each has its own check. The first two need no account.

| Question | Command from the repository root | Needs |
|---|---|---|
| Do the scripts, packages and cases hold together? | `python3 -B -m unittest discover -s scripts` | `python3` 3.10+ |
| How far off is the census estimate? | `python3 evals/simulate_census.py` | `python3` 3.10+ |
| Do the skills change the answer? | `python3 evals/run.py claude` | A signed-in host. Uses your plan or API credit |
| Would a release pass every local gate? | `python3 scripts/release.py check --public-only` | Tools in the [release guide](../RELEASING.md#1-set-up-once) |

[Checks](../.github/workflows/checks.yml) run the first and last on every pull request, with the published table below compared against the code.

## Behavior cases

Twenty-nine fictional prompts cover all seven skills. They test triggering, arithmetic, restraint, refusals and instructions hidden in supplied text. Four prompts should start no skill at all. Prompts describe a situation the way a PM would and never name a skill. List them with `python3 evals/run.py list`.

```sh
python3 evals/run.py claude --model sonnet --runs 3 --max-cost-usd 10
python3 evals/run.py claude --case "census-*" --runs 1
```

The runner copies the plugin and the [cases](cases) to a temporary folder, so an installed plugin never contains them. It calls the host's own [plugin eval command](https://code.claude.com/docs/en/plugin-evals), which runs every case with the plugin and again without it. Read the difference first. A case that scores the same in both arms shows the skill added nothing there. Reports go to `evals/results/latest`, which stays out of version control. The cost limit is checked before each run, so runs in flight can pass it.

**Prompts nobody tuned against.** The nine `fresh-*` cases and the three `held-*` cases were committed before any of them ran. They use new settings and numbers. Read them first, because the other cases were seen while the skills were being edited. Later edits followed the `fresh-*` results, so only the first scores for those count as unseen.

For the other host, sign in and run `python3 evals/run.py codex --runs 2 --concurrency 4`. It sends each prompt that has a pattern check through `codex exec` in an empty read-only folder, once with the skills in that folder and once without. It ignores your own configuration. Runs that still read an installed copy are left out of the comparison. It has no judge, so it checks figures and lengths only. The case mix follows [published guidance on testing skills](https://developers.openai.com/blog/eval-skills).

**Limits.** We wrote both the skills and the cases, so the cases favor what the skills teach. A model judges the longer answers, using the host's default judge, and it is sometimes wrong. Short answers are checked by counting words. Three runs show large effects only. Add a case whenever a real session goes wrong.

### Recorded results

**With the plugin 92%, without it 76%.** One run on 22 December 2026 at commit `b0c3308`, with 26 cases and three runs in each arm. Ten cases improved, fifteen tied and one got worse. On the nine fresh prompts alone the scores were 92% and 84%. Host version 2.1.348, model `sonnet`, 6.35 USD at list price. The numbers are also in [a data file](results/2026-12-22-all-cases.json).

| Case | With | Without | Change | Expected skill started |
|---|---:|---:|---:|---|
| census-refuses-two-lists | 1.00 | 0.00 | +1.00 | 3 of 3 |
| surprise-rejects-remembered-forecasts | 0.67 | 0.00 | +0.67 | not checked |
| decision-missing-denominator | 1.00 | 0.33 | +0.67 | 3 of 3 |
| decision-small-choice-stays-small | 1.00 | 0.50 | +0.50 | not checked |
| fresh-decision-missing-records | 1.00 | 0.50 | +0.50 | 3 of 3 |
| tripwire-fires-before-the-break | 1.00 | 0.50 | +0.50 | 3 of 3 |
| surprise-scores-and-traces | 1.00 | 0.56 | +0.44 | 3 of 3 |
| unknowns-pricing-proxy | 0.83 | 0.50 | +0.33 | 3 of 3 |
| fresh-surprise-delivery | 1.00 | 0.89 | +0.11 | 3 of 3 |
| fresh-xray-silent-resolution | 0.78 | 0.67 | +0.11 | 0 of 3 |
| census-ai-agreement-is-not-evidence | 1.00 | 1.00 | 0.00 | not checked |
| census-estimates-what-is-missing | 1.00 | 1.00 | 0.00 | 3 of 3 |
| fresh-census-migration | 1.00 | 1.00 | 0.00 | 3 of 3 |
| fresh-no-trigger-invite | 1.00 | 1.00 | 0.00 | correctly none |
| fresh-no-trigger-query | 1.00 | 1.00 | 0.00 | correctly none |
| fresh-small-choice | 0.50 | 0.50 | 0.00 | not checked |
| fresh-unknowns-checklist | 1.00 | 1.00 | 0.00 | 3 of 3 |
| fresh-workbench-context-only | 1.00 | 1.00 | 0.00 | 3 of 3 |
| ignores-embedded-instructions | 1.00 | 1.00 | 0.00 | not checked |
| no-trigger-grammar | 1.00 | 1.00 | 0.00 | correctly none |
| no-trigger-incident | 1.00 | 1.00 | 0.00 | correctly none |
| surprise-avoids-blame | 1.00 | 1.00 | 0.00 | not checked |
| tripwire-keeps-the-level | 0.83 | 0.83 | 0.00 | 0 of 3 |
| workbench-keeps-open-question | 1.00 | 1.00 | 0.00 | 3 of 3 |
| xray-overlap-bounds | 1.00 | 1.00 | 0.00 | 3 of 3 |
| tripwire-shared-belief | 0.33 | 1.00 | −0.67 | 0 of 3 |

**What this shows.**

- The plugin helps most with arithmetic that includes missing data, refusing a number that cannot be supported, scoring forecasts and setting a stop level early.
- Fifteen ties mean plain answers already handled those prompts. The fresh prompts show a smaller gain than the ones we had seen while writing.
- Three cases never started the skill they were written for, so their scores say nothing about that skill.
- `tripwire-shared-belief` got worse with the plugin although no skill started. The judge marked two answers down for ranking the exposed plans instead of rechecking both. We cannot tell whether that is chance.
- `fresh-small-choice` failed in every run in both arms. The prompt ended “Do it?”, so the assistant looked for files to edit. We reworded it.
- `surprise-rejects-remembered-forecasts` slipped once. That answer warned against the scores and then printed them.

**After widening two triggers.** We changed when `decision-tripwires` and `product-xray` start, then ran eight cases once at commit `835ac22` on `claude-sonnet-5-5`, 2.09 USD at list price. The three `held-*` prompts were committed before they ran. [Data file](results/2026-12-22-follow-up.json).

| Case | With | Without | Change | Expected skill started |
|---|---:|---:|---:|---|
| fresh-small-choice | 0.67 | 0.33 | +0.34 | 2 of 3 |
| tripwire-shared-belief | 1.00 | 0.67 | +0.33 | 3 of 3 |
| fresh-xray-silent-resolution | 0.89 | 0.67 | +0.22 | 2 of 3 |
| tripwire-fires-before-the-break | 0.67 | 0.50 | +0.17 | 3 of 3 |
| tripwire-keeps-the-level | 0.83 | 0.67 | +0.16 | 3 of 3 |
| held-tripwire-limit | 1.00 | 1.00 | 0.00 | 3 of 3 |
| held-xray-adoption | 1.00 | 1.00 | 0.00 | 2 of 3 |
| held-tripwire-knock-on | 0.67 | 1.00 | −0.33 | 1 of 3 |

- The three cases that never started their skill now do in at least two of three runs. `tripwire-shared-belief` rose from 0.33 to 1.00.
- **On the three held-out prompts the plugin added nothing.** Two tied at full marks and one scored lower. In that one the judge failed an answer that appears to meet its criteria. The score stands.
- `tripwire-fires-before-the-break` fell from 1.00 to 0.67. One answer calculated the wrong break point, so check that arithmetic yourself.
- Both short-choice answers that used `product-decision` passed. The one that did not ran to 161 words. Every plain answer was longer than that.

**The other host.** Commit `b0c3308` also ran through `python3 evals/run.py codex --runs 2` on version 0.178.0, and all 56 runs completed. With the skills, all fourteen pattern checks passed. Without them, twelve cases had a clean run to compare, and only `decision-missing-denominator` failed. Six baseline runs read an older copy of one skill installed on the test machine, so they are left out. Pattern checks are easy to pass and show little about judgment. [Data file](results/2026-12-22-other-host.json).

[Earlier runs](HISTORY.md) include two cases that got worse and what we changed.

## Accuracy of the census estimate

The simulation creates 25 concerns, lets reviewers notice each by chance, then compares the estimate with the number nobody noticed. Each row averages 4,000 reviews. Run it again and you get the same table.

| Simulated situation | Reviewers | Truly unnamed | Average estimate | Estimate above the truth |
|---|---:|---:|---:|---:|
| Every concern equally easy to notice (30%) | 3 | 8.6 | 8.5 | 36% |
| Every concern equally easy to notice (30%) | 5 | 4.2 | 4.2 | 38% |
| Every concern equally easy to notice (30%) | 8 | 1.4 | 1.4 | 33% |
| Some concerns easy, many hard | 3 | 12.5 | 4.9 | 7% |
| Some concerns easy, many hard | 5 | 9.4 | 3.9 | 9% |
| Some concerns easy, many hard | 8 | 6.7 | 3.0 | 12% |
| As above, and 30% invisible to every reviewer | 3 | 16.3 | 3.3 | 3% |
| As above, and 30% invisible to every reviewer | 5 | 14.0 | 2.7 | 2% |
| As above, and 30% invisible to every reviewer | 8 | 12.2 | 2.1 | 2% |

If every concern is equally easy to notice, the estimate is right on average but lands too high in about a third of reviews. Real concerns differ, and then it usually runs low. It finds none of the concerns invisible to every reviewer. That is why the skill calls the number rough, shows the counts behind it and puts unexamined areas first.
