# PM Unknown Unknowns

Bring the choice you face, what you would do today and the constraint you cannot break. Ask for one recommendation and the observation that would reverse it.

## Try a decision

> Use Product Decision. We have one slot to increase first orders this month. We can fix an error that affects 75 new shops, 20 of which order anyway. Or we can guide 500 shops through setup. We estimate a 12 percentage point lift in first orders for those 500. The work costs the same. Which should we fund?

In this fictional case, guided setup projects 60 additional shops ordering. Even a perfect error fix could recover at most 55. The estimate carries the recommendation. Below 11 percentage points the fix could win, depending on how many orders it actually recovers. Ask how the team estimated the lift before funding the work.

## Seven ways to use the plugin

| Ask for | Use it when | Follow-up question |
|---|---|---|
| Product Decision | You must choose, launch, defer or stop | What am I giving up? |
| PM Unknown Unknowns | A plan rests on an untested belief | What would we observe if our explanation were wrong? |
| Product X-Ray | Several sources tell conflicting stories | Who drops out between entry and the reported outcome? |
| Blind Spot Census | Several people have listed concerns separately | What has nobody examined, and who should look next? |
| Decision Tripwires | A plan is under way, or a belief behind it failed | What should interrupt us, and which other plans share this? |
| Surprise Review | A result arrived, or a bet needs forecasts first | Was it knowable, and what changes in how we look? |
| Discovery Workbench | You have findings or a prior register | Which predictions were tested and which decisions changed? |

For dollar-prefixed commands use `$product-decision`, `$pm-unknown-unknowns`, `$product-xray`, `$blind-spot-census`, `$decision-tripwires`, `$surprise-review` or `$discovery-workbench`. For slash commands use `/pm-unknown-unknowns:product-decision` with the corresponding skill name after the colon.

## Ask how much is still missing

> Use Blind Spot Census. Four people listed launch risks before seeing one another's lists. Together they named 11. Six came from one person only and two from exactly two people. Everyone covered the same areas. Have we looked hard enough?

Probably not. The overlap suggests roughly four more that these reviewers could still name, `3/4 × 6 × 5 / (2 × 3) = 3.75`. The figure is rough, usually low and silent about areas nobody covered. If most concerns had been named by three or four people, another review of the same kind would add little.

After the launch, use Surprise Review. It sorts each surprise by origin. Someone raised it, someone knew and was not asked, a signal went unread, or nothing earlier was found. Each origin changes the next review differently.

## Decide what should interrupt the plan

> Use Decision Tripwires. We are cutting our plan from 50 to 40. We sell 100 a month and expect 140. Pausing the offer takes five days. What should make us stop?

New sales add 600 and each existing customer who switches costs 10, so the gain is gone at 60 switches. Fire at 30, read weekly. At two switches a day that leaves 15 days to do a five-day job. Agree on the level before the first reading.

## Local review

Ask for a chat summary or request a new JSON snapshot and an offline HTML dashboard. Supply the prior snapshot to check history and see new or updated findings. Follow-ups can remain due after a human closes a decision. Dates use the snapshot day. No background job sends reminders.

Blind Spot Census, Decision Tripwires and Surprise Review can also check JSON files and write an offline page. The four scripts use `python3` version 3.10+ with no extra packages. Each reads only the files you name, writes only a new page you name and sends nothing. Search and filtering run locally. Keep exports private. Your assistant controls its own tools. Use redacted evidence and verify recommendations before acting.

Based on Manoj Ganapathi’s [original field guide](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) and *Unknown Unknowns PM Playbook*.

[Install and update](https://github.com/ManojG1978/pm-unknown-unknowns#install) · [Worked decisions](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/examples/decisions.md) · [Rollout replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/contract-review) · [Blind spot replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/blind-spots) · [Tripwire replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/tripwires) · [Tests and evidence](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/evals) · [Method](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/METHODOLOGY.md) · [Privacy](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/PRIVACY.md) · [Support](https://github.com/ManojG1978/pm-unknown-unknowns/issues)

## Install with a slash command

```text
/plugin install pm-unknown-unknowns --marketplace ManojG1978/pm-unknown-unknowns
```

Start a fresh session and try the first prompt.
