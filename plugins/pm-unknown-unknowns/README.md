# PM Unknown Unknowns

Bring the choice you face, what you would do today and the constraint you cannot break. Ask for one recommendation and the observation that would reverse it.

## Try a decision

> Use Product Decision. We have one slot to increase first orders this month. We can fix an error that affects 75 new shops, 20 of which order anyway. Or we can guide 500 shops through setup. We estimate a 12 percentage point lift in first orders for those 500. The work costs the same. Which should we fund?

In this fictional case, guided setup projects 60 additional shops ordering. Even a perfect error fix could recover at most 55. The estimate carries the recommendation. Below 11 percentage points the fix could win, depending on how many orders it actually recovers. Ask how the team estimated the lift before funding the work.

## Four ways to use the plugin

| Ask for | Use it when | Follow-up question |
|---|---|---|
| Product Decision | You must choose, launch, defer or stop | What am I giving up? |
| PM Unknown Unknowns | A plan rests on an untested belief | What would we observe if our explanation were wrong? |
| Product X-Ray | Several sources tell conflicting stories | Who drops out between entry and the reported outcome? |
| Discovery Workbench | You have findings or a prior register | Which predictions were tested and which decisions changed? |

For dollar-prefixed commands use `$product-decision`, `$pm-unknown-unknowns`, `$product-xray` or `$discovery-workbench`. For slash commands use `/pm-unknown-unknowns:product-decision` with the corresponding skill name after the colon.

## Local review

Ask for a chat summary or request a new JSON snapshot and an offline HTML dashboard. Supply the prior snapshot to check history and see new or updated findings. Follow-ups can remain due after a human closes a decision. Dates use the snapshot day. No background job sends reminders.

The renderer uses `python3` version 3.10+ with no extra packages. It reads only the selected snapshots, writes a new page and sends nothing. Search and filtering run locally. Keep exports private. Your assistant controls its own tools. Use redacted evidence and verify recommendations before acting.

Based on Manoj Ganapathi’s [original field guide](https://www.linkedin.com/pulse/your-ai-too-polite-save-you-field-guide-finding-manoj-ganapathi-tqwsc/) and *Unknown Unknowns PM Playbook*.

[Install and update](https://github.com/ManojG1978/pm-unknown-unknowns#install) · [Worked decisions](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/examples/decisions.md) · [Rollout replay](https://github.com/ManojG1978/pm-unknown-unknowns/tree/main/examples/contract-review) · [Method](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/METHODOLOGY.md) · [Privacy](https://github.com/ManojG1978/pm-unknown-unknowns/blob/main/PRIVACY.md) · [Support](https://github.com/ManojG1978/pm-unknown-unknowns/issues)

## Install with a slash command

```text
/plugin install pm-unknown-unknowns --marketplace ManojG1978/pm-unknown-unknowns
```

Start a fresh session and try the first prompt.
