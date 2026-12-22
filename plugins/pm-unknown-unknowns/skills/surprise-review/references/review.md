# Review format 1

UTF-8 JSON. Use exactly these keys. Text values are nonempty unless noted. Dates are YYYY-MM-DD. Example with invented data:

```json
{
  "title": "Reminder pilot",
  "as_of": "2026-06-30",
  "decision": "Extend reminders to every region",
  "forecasts": [{
    "id": "P1",
    "claim": "Fewer than 5% of rescheduled customers call dispatch",
    "by": "Product manager",
    "made": "2026-06-01",
    "chance": 80,
    "due": "2026-06-30",
    "outcome": "no",
    "settled": "2026-06-30",
    "evidence": "Call log, 1–28 June. 41 of 500 called."
  }],
  "surprises": [{
    "id": "U1",
    "what": "Customers called to ask whether the same technician was coming",
    "effect": "harm",
    "forecast": "P1",
    "noticed": "2026-06-09",
    "origin": "unread",
    "first_signal": "2026-04-20",
    "evidence": "April call notes mention the question nine times",
    "next_time": "Proposed: support reads tagged call notes weekly during a pilot"
  }]
}
```

- `chance` is a whole number from 1 to 99, the stated chance that the claim turns out true.
- `outcome` is `open`, `yes`, `no` or `void`. For `open`, set `settled` to an empty string and say in `evidence` what will settle it. Otherwise `settled` is the date of the evidence, after `made` and no later than `as_of`.
- `surprises` can be an empty list. `effect` is `harm`, `benefit` or `mixed`. `forecast` is a forecast ID, or `none` if nobody forecast anything about it.
- `origin` is `raised`, `held`, `unread` or `unfound`. The first three need a `first_signal` date no later than `noticed`. For `unfound`, set it to an empty string and name the records searched in `evidence`.
- IDs are unique and use ASCII letters, digits, hyphens or underscores.

Save a snapshot when the forecasts are made. In a later snapshot advance `as_of` and keep the title, every forecast's wording, chance and dates, and every settled result. New forecasts must be dated on or after the earlier snapshot. A surprise keeps its description and the day it was noticed, but its origin can change if an earlier signal turns up. Without an earlier snapshot, forecast dates are only as reported.
