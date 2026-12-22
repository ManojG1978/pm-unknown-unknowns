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

Use `/pm-unknown-unknowns:product-decision` followed by your brief. For other reviews, replace the skill name after the colon with `pm-unknown-unknowns`, `product-xray`, `blind-spot-census`, `decision-tripwires`, `surprise-review` or `discovery-workbench`. You can also ask for a skill by name.

## Ask how much is still missing

> Use Blind Spot Census. Four people listed launch risks before seeing one another's lists. Together they named 11. Six came from one person only and two from exactly two people. Everyone covered the same areas. Have we looked hard enough?

Probably not. The overlap suggests roughly four more that these reviewers could still name, `3/4 × 6 × 5 / (2 × 3) = 3.75`. The figure is rough, usually low and silent about areas nobody covered. If most concerns had been named by three or four people, another review of the same kind would add little.

After the launch, use Surprise Review. It sorts each surprise by origin. Someone raised it, someone knew and was not asked, a signal went unread, or nothing earlier was found. Each origin changes the next review differently.

## Decide what should interrupt the plan

> Use Decision Tripwires. We are cutting our plan from 50 to 40. We sell 100 a month and expect 140. Pausing the offer takes five days. What should make us stop?

New sales add 600 and each existing customer who switches costs 10, so the gain is gone at 60 switches. Fire at 30, read weekly. At two switches a day that leaves 15 days to do a five-day job. Agree on the level before the first reading.

## Revisit the decision in chat

> Use Discovery Workbench. The team funded guided setup. In the first month we could reach only 200 shops. Our estimate of 12 percentage points has yet to be tested. What should we reconsider?

At the same assumed lift, 200 shops would yield 24 additional first orders. The import fix would need 25 to beat it. The updated reach changes the comparison. It cannot tell us how many orders either project actually recovered.

Ask for a dated table or a JSON snapshot in the conversation. Save the snapshot privately and supply it with new evidence next time. Keep the original predictions and distinguish new evidence from an actual change of plan.

## Directory edition and privacy

This edition includes seven text-based skills. Reviews happen in chat. It includes no scripts, automated validator, background monitoring, connectors or external services. Use redacted inputs. The publisher receives no chat data through this plugin. The host processes conversations under its own data settings. Verify the analysis and retain control over decisions.

Based on Manoj Ganapathi’s [original field guide](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) and *Unknown Unknowns PM Playbook*.

[Worked decisions](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/examples/decisions.md) · [Blind spot replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/blind-spots) · [Tripwire replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/tripwires) · [Tests and evidence](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/evals) · [Method](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/METHODOLOGY.md) · [Privacy](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/PRIVACY.md) · [Support](https://github.com/ManojG1978/pm-unknown-unknowns/issues)

## Install from the directory

Add PM Unknown Unknowns from the directory, then start a fresh session and try the first prompt.
