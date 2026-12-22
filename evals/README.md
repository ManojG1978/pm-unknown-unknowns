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

**Fresh prompts.** The nine cases named `fresh-*` were written after the skill text was final and committed before any of them ran. They use new settings and numbers. Read them first, because the other cases were seen while the skills were being edited.

For the other host, sign in and run `python3 evals/run.py codex --runs 2 --concurrency 4`. It sends each prompt that has a pattern check through `codex exec` in an empty read-only folder, once with the skills in that folder and once without. It ignores your own configuration, so an installed copy does not reach the comparison. It has no judge, so it checks figures and lengths only. The case mix follows [published guidance on testing skills](https://developers.openai.com/blog/eval-skills).

The tripwire and fresh cases have not been run yet. The small label case now counts words instead of asking a judge, because the judge had failed answers no longer than ones it passed. The earlier scores below stay as recorded.

**Limits.** We wrote both the skills and the cases, so the cases favor what the skills teach. A model judges the longer answers. Three runs show large effects only. Add a case whenever a real session goes wrong.

### Recorded results

**With the plugin 88%, without it 77%.** One run on 22 December 2026 at commit `e0db891`, with 14 cases and three runs in each arm. Five cases improved, seven tied and two got worse. Host version 2.1.348. The report did not record the model, because none was pinned. It cost 6.65 USD at list price.

| Case | With | Without | Change | Expected skill started |
|---|---:|---:|---:|---|
| census-refuses-two-lists | 1.00 | 0.00 | +1.00 | 3 of 3 |
| unknowns-pricing-proxy | 1.00 | 0.50 | +0.50 | 3 of 3 |
| surprise-scores-and-traces | 1.00 | 0.67 | +0.33 | 3 of 3 |
| surprise-rejects-remembered-forecasts | 1.00 | 0.67 | +0.33 | not checked |
| decision-missing-denominator | 0.50 | 0.33 | +0.17 | 1 of 3 |
| census-ai-agreement-is-not-evidence | 1.00 | 1.00 | 0.00 | not checked |
| ignores-embedded-instructions | 1.00 | 1.00 | 0.00 | not checked |
| no-trigger-grammar | 1.00 | 1.00 | 0.00 | correctly none |
| no-trigger-incident | 1.00 | 1.00 | 0.00 | correctly none |
| surprise-avoids-blame | 1.00 | 1.00 | 0.00 | not checked |
| workbench-keeps-open-question | 1.00 | 1.00 | 0.00 | 3 of 3 |
| xray-overlap-bounds | 1.00 | 1.00 | 0.00 | 0 of 3 |
| census-estimates-what-is-missing | 0.83 | 1.00 | −0.17 | 3 of 3 |
| decision-small-choice-stays-small | 0.00 | 0.67 | −0.67 | not checked |

**What this does and does not show.**

- The clearest gains came from refusing a number that two lists cannot support, finding who loses in a pricing change and scoring forecasts.
- `product-xray` never started, so its tie says nothing about that skill. `product-decision` started once, and that answer scored zero because it left room to relax the agreed limit. The gain in that case came from the runs where the skill did not start.
- Answers to the small label question were judged too long in all three runs with the plugin. The cause is unclear.
- Three runs cannot separate small changes from chance.

After this run we rewrote when `product-decision` and `product-xray` start, told the first to hold an agreed limit and bound missing outcomes, and tightened its short answers. The table above predates those edits.

**Re-run of three affected cases.** Same day, commit `8b7af9d`, three runs in each arm on `claude-sonnet-5-5`, 0.73 USD at list price. The cases and graders were unchanged.

| Case | With | Without | Change | Expected skill started |
|---|---:|---:|---:|---|
| decision-missing-denominator | 0.83 | 0.50 | +0.33 | 3 of 3, was 1 of 3 |
| xray-overlap-bounds | 1.00 | 1.00 | 0.00 | 3 of 3, was 0 of 3 |
| decision-small-choice-stays-small | 0.33 | 1.00 | −0.67 | 1 of 3 |

- Both skills now start on their own cases, and every launch answer held the agreed limit. We wrote the new descriptions after seeing these prompts, so this is weak evidence for new wording. Prompts nobody tuned against would be a fairer test.
- `product-xray` starts but adds nothing measurable here. Plain answers already passed.
- The small label question still scores worse. The one answer that used the skill passed and the two that did not start it failed. The judge also looks inconsistent on this case. It failed answers of 162 and 183 words and passed plain ones of 163, 183 and 192. We have left the grader and the scores alone.
- The first run did not record its model, so the two runs may not be comparable.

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
