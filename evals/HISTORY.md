# Earlier behavior runs

The [latest results](README.md#recorded-results) replace these. They stay here unedited so changes can be traced. The small label case used a judge then and counts words now, so its scores are not comparable across runs.

## First run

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

## Re-run of three affected cases

Same day, commit `8b7af9d`, three runs in each arm on `claude-sonnet-5-5`, 0.73 USD at list price. The cases and graders were unchanged.

| Case | With | Without | Change | Expected skill started |
|---|---:|---:|---:|---|
| decision-missing-denominator | 0.83 | 0.50 | +0.33 | 3 of 3, was 1 of 3 |
| xray-overlap-bounds | 1.00 | 1.00 | 0.00 | 3 of 3, was 0 of 3 |
| decision-small-choice-stays-small | 0.33 | 1.00 | −0.67 | 1 of 3 |

- Both skills now start on their own cases, and every launch answer held the agreed limit. We wrote the new descriptions after seeing these prompts, so this is weak evidence for new wording. Prompts nobody tuned against would be a fairer test.
- `product-xray` starts but adds nothing measurable here. Plain answers already passed.
- The small label question still scores worse. The one answer that used the skill passed and the two that did not start it failed. The judge also looks inconsistent on this case. It failed answers of 162 and 183 words and passed plain ones of 163, 183 and 192. We have left the grader and the scores alone.
- The first run did not record its model, so the two runs may not be comparable.
