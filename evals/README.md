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

Fourteen fictional prompts cover all six skills. They test triggering, arithmetic, restraint, refusals and instructions hidden in supplied text. Two prompts should start no skill at all. Prompts describe a situation the way a PM would and never name a skill. List them with `python3 evals/run.py list`.

```sh
python3 evals/run.py claude --runs 3 --max-cost-usd 10
python3 evals/run.py claude --case "census-*" --runs 1
```

The runner copies the plugin and the [cases](cases) to a temporary folder, so an installed plugin never contains them. It calls the host's own [plugin eval command](https://code.claude.com/docs/en/plugin-evals), which runs every case with the plugin and again without it. Read the difference first. A case that scores the same in both arms shows the skill added nothing there. Reports go to `evals/results/latest`, which stays out of version control. The cost limit is checked before each run, so runs in flight can pass it.

For the other host, install the plugin, then run `python3 evals/run.py codex`. It sends each prompt that has a pattern check through `codex exec` in a read-only sandbox. It has no comparison arm and no judge, so treat it as a smoke test. The case mix follows [published guidance on testing skills](https://developers.openai.com/blog/eval-skills).

**Limits.** We wrote both the skills and the cases, so the cases favor what the skills teach. A model judges the longer answers. Three runs show large effects only. Add a case whenever a real session goes wrong.

### Recorded results

No behavior run has been recorded for this version. Installation and passing tests cannot show that answers improve. When a run is published here it will name the model, host version, run count, both arms and every case, including those with no gain.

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
