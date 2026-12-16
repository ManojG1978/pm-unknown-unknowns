# Contract review | One fictional case, three reviews

A legal AI team wants to fund faster summaries and widen its rollout. Its dashboard shows 100% coverage. Why are coordinators still using spreadsheets?

This example applies the [method from the original article](../../METHODOLOGY.md) to an unnamed, fictional contract review tool. It describes no real provider or customer. The scenario, data, decisions and follow-up here were created for this exercise. They provide no legal guidance or evidence of real product performance.

## Try it without seeing the answer

Start with [the brief](brief.md) alone. Use a fresh conversation if you want an independent perspective. For Claude Code use the prefix `/pm-unknown-unknowns:` followed by the skill name in place of the dollar form. These are replay prompts. Exact wording and findings will vary.

1. **PM Unknown Unknowns** — `$pm-unknown-unknowns Should we fund faster summaries and expand? Challenge this bet using only the May 4 brief.` Compare with [the decision review](decision.md). Which observation did the comparison add?
2. **Product X-Ray** — `$product-xray Audit the May 4 packet for overlooked risks and opportunities. Trace normal and recovery journeys. Fit the checks into the available session.` Compare with [the product audit](xray.md). Which two signals depend on the same missing data?
3. **Discovery Workbench** — `$discovery-workbench Create a May 4 register from these findings. Keep the predictions stable and show me the next review.` Compare with [the initial snapshot](register.json). Then supply [the follow-up](follow-up.md) and ask for a May 11 update with the prior file preserved. See [the new snapshot](next.json) and [decision debrief](debrief.md). Which questions did the exercise leave open?

## Open the interactive example

From a checkout at the repository root, run with Python 3.10 or newer. Choose unused output filenames.

```sh
tool=plugins/pm-unknown-unknowns/skills/discovery-workbench/scripts/render.py
python3 "$tool" examples/contract-review/register.json may4.html
python3 "$tool" examples/contract-review/next.json may11.html --previous examples/contract-review/register.json
```

Open the local HTML files in a browser. Expand a finding, search its evidence or filter by decision. Totals describe the whole snapshot. The view is read-only. To add evidence, append to the JSON history in a new file and regenerate. The validator checks structure and history preservation. A reviewer must check whether the evidence supports the conclusion.
