# Review format 1

UTF-8 JSON. Use exactly these keys. Text values are nonempty unless noted. Dates are YYYY-MM-DD. Example with invented data:

| Where | Key | Example value |
|---|---|---|
| top level | `title` | `"Reminder pilot"` |
| top level | `as_of` | `"2026-06-30"` |
| top level | `decision` | `"Extend reminders to every region"` |
| top level | `forecasts` | list of entries, see each of `forecasts` below |
| top level | `surprises` | list of entries, see each of `surprises` below |
| each of `forecasts` | `id` | `"P1"` |
| each of `forecasts` | `claim` | `"Fewer than 5% of rescheduled customers call dispatch"` |
| each of `forecasts` | `by` | `"Product manager"` |
| each of `forecasts` | `made` | `"2026-06-01"` |
| each of `forecasts` | `chance` | `80` |
| each of `forecasts` | `due` | `"2026-06-30"` |
| each of `forecasts` | `outcome` | `"no"` |
| each of `forecasts` | `settled` | `"2026-06-30"` |
| each of `forecasts` | `evidence` | `"Call log, 1–28 June. 41 of 500 called."` |
| each of `surprises` | `id` | `"U1"` |
| each of `surprises` | `what` | `"Customers called to ask whether the same technician was coming"` |
| each of `surprises` | `effect` | `"harm"` |
| each of `surprises` | `forecast` | `"P1"` |
| each of `surprises` | `noticed` | `"2026-06-09"` |
| each of `surprises` | `origin` | `"unread"` |
| each of `surprises` | `first_signal` | `"2026-04-20"` |
| each of `surprises` | `evidence` | `"April call notes mention the question nine times"` |
| each of `surprises` | `next_time` | `"Proposed: support reads tagged call notes weekly during a pilot"` |

- `chance` is a whole number from 1 to 99, the stated chance that the claim turns out true.
- `outcome` is `open`, `yes`, `no` or `void`. For `open`, set `settled` to an empty string and say in `evidence` what will settle it. Otherwise `settled` is the date of the evidence, after `made` and no later than `as_of`.
- `surprises` can be an empty list. `effect` is `harm`, `benefit` or `mixed`. `forecast` is a forecast ID, or `none` if nobody forecast anything about it.
- `origin` is `raised`, `held`, `unread` or `unfound`. The first three need a `first_signal` date no later than `noticed`. For `unfound`, set it to an empty string and name the records searched in `evidence`.
- IDs are unique and use ASCII letters, digits, hyphens or underscores.

Save a snapshot when the forecasts are made. In a later snapshot advance `as_of` and keep the title, every forecast's wording, chance and dates, and every settled result. New forecasts must be dated on or after the earlier snapshot. A surprise keeps its description and the day it was noticed, but its origin can change if an earlier signal turns up. Without an earlier snapshot, forecast dates are only as reported.
