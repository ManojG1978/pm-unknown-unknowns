# Plan format 1

UTF-8 JSON, one file per decision. Use exactly these keys. Text values are nonempty unless noted. Dates are YYYY-MM-DD. Example with invented data:

```json
{
  "title": "Cheaper plan",
  "as_of": "2026-09-21",
  "decision": "Offer the 40-credit plan to new customers",
  "owner": "Pricing lead",
  "status": "active",
  "beliefs": [{
    "id": "existing-stay",
    "belief": "Existing customers keep their current plan",
    "standing": "untested",
    "evidence": "No switching data before launch"
  }],
  "tripwires": [{
    "id": "T1",
    "belief": "existing-stay",
    "signal": "Existing customers who switched, running total",
    "source": "Weekly billing report, plan changes tab",
    "reader": "Billing analyst (proposed)",
    "direction": "rise",
    "level": 30,
    "breaks_at": 60,
    "days_to_act": 5,
    "next_read": "2026-09-28",
    "action": "Pause the offer for existing accounts",
    "actor": "Pricing lead",
    "readings": [{"date": "2026-09-14", "value": 22, "source": "Billing report, week 37"}],
    "response": ""
  }]
}
```

- `status` is `active` or `ended`. An ended decision is never listed for reopening.
- A belief `id` is shared across plans. Two plans that use the same ID must use the same `belief` text. `standing` is `untested`, `holds` or `failed`, with its source in `evidence`. A failed belief stays failed. If something changed, add a new belief.
- `direction` is `rise` if higher readings are worse, or `fall` if lower ones are. `level` must trip before `breaks_at`. Both are numbers in the unit named in `signal`.
- `days_to_act` is a whole number of days between noticing and the action taking effect.
- `next_read` is the date the next reading is due, on or after the latest reading. A date before the newest snapshot supplied counts as unread.
- `readings` can be an empty list. Dates run forward and none is later than `as_of`.
- `response` is empty until a tripwire fires. Then record what a human decided, when and where that is documented.
- IDs are unique in a file and use ASCII letters, digits, hyphens or underscores.

In a later snapshot advance `as_of` and append readings. Keep the title, every belief's wording, every tripwire's signal, direction, level, break point and days to act, every earlier reading and any recorded response, which can be added to but not changed. The next reading date, reader, source, action and actor can change.
