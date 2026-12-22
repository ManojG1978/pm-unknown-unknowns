# Plan format 1

UTF-8 JSON, one file per decision. Use exactly these keys. Text values are nonempty unless noted. Dates are YYYY-MM-DD. Example with invented data:

| Where | Key | Example value |
|---|---|---|
| top level | `title` | `"Cheaper plan"` |
| top level | `as_of` | `"2026-09-21"` |
| top level | `decision` | `"Offer the 40-credit plan to new customers"` |
| top level | `owner` | `"Pricing lead"` |
| top level | `status` | `"active"` |
| top level | `beliefs` | list of entries, see each of `beliefs` below |
| top level | `tripwires` | list of entries, see each of `tripwires` below |
| each of `beliefs` | `id` | `"existing-stay"` |
| each of `beliefs` | `belief` | `"Existing customers keep their current plan"` |
| each of `beliefs` | `standing` | `"untested"` |
| each of `beliefs` | `evidence` | `"No switching data before launch"` |
| each of `tripwires` | `id` | `"T1"` |
| each of `tripwires` | `belief` | `"existing-stay"` |
| each of `tripwires` | `signal` | `"Existing customers who switched, running total"` |
| each of `tripwires` | `source` | `"Weekly billing report, plan changes tab"` |
| each of `tripwires` | `reader` | `"Billing analyst (proposed)"` |
| each of `tripwires` | `direction` | `"rise"` |
| each of `tripwires` | `level` | `30` |
| each of `tripwires` | `breaks_at` | `60` |
| each of `tripwires` | `days_to_act` | `5` |
| each of `tripwires` | `next_read` | `"2026-09-28"` |
| each of `tripwires` | `action` | `"Pause the offer for existing accounts"` |
| each of `tripwires` | `actor` | `"Pricing lead"` |
| each of `tripwires` | `readings` | list of entries, see each of `readings` below |
| each of `tripwires` | `response` | `""` |
| each of `readings` in each of `tripwires` | `date` | `"2026-09-14"` |
| each of `readings` in each of `tripwires` | `value` | `22` |
| each of `readings` in each of `tripwires` | `source` | `"Billing report, week 37"` |

- `status` is `active` or `ended`. An ended decision is never listed for reopening.
- A belief `id` is shared across plans. Two plans that use the same ID must use the same `belief` text. `standing` is `untested`, `holds` or `failed`, with its source in `evidence`. A failed belief stays failed. If something changed, add a new belief.
- `direction` is `rise` if higher readings are worse, or `fall` if lower ones are. `level` must trip before `breaks_at`. Both are numbers in the unit named in `signal`.
- `days_to_act` is a whole number of days between noticing and the action taking effect.
- `next_read` is the date the next reading is due, on or after the latest reading. A date before the newest snapshot supplied counts as unread.
- `readings` can be an empty list. Dates run forward and none is later than `as_of`.
- `response` is empty until a tripwire fires. Then record what a human decided, when and where that is documented.
- IDs are unique in a file and use ASCII letters, digits, hyphens or underscores.

In a later snapshot advance `as_of` and append readings. Keep the title, every belief's wording, every tripwire's signal, direction, level, break point and days to act, every earlier reading and any recorded response, which can be added to but not changed. The next reading date, reader, source, action and actor can change.
