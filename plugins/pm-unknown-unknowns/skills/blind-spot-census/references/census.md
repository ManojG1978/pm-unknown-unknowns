# Census format 1

UTF-8 JSON. Use exactly these keys. Text values are nonempty. Example with invented data:

```json
{
  "title": "Reminder rollout",
  "as_of": "2026-05-15",
  "decision": "Turn on automatic reminders for every region",
  "areas": ["Customers", "Dispatch", "Contracts"],
  "scope": ["Customers", "Dispatch"],
  "sources": [{
    "id": "S1",
    "role": "Support lead",
    "kind": "person",
    "separate": true,
    "covered": ["Customers", "Dispatch"]
  }],
  "concerns": [{
    "id": "C1",
    "area": "Customers",
    "concern": "Messages to landlines never arrive",
    "named_by": ["S1"],
    "standing": "open",
    "note": "Support log, April. Check the number type before sending."
  }]
}
```

- `areas` lists everything the decision touches, agreed before reading the lists. `scope` holds the areas every counted source was asked to examine.
- `kind` is `person`, `ai` or `record`. A record is an existing body of evidence, such as a support log reviewed on its own. All `ai` sources count as one.
- `separate` is `true` only if the list was finished before its author saw another. Other sources stay visible and leave the estimate.
- `covered` lists areas the source actually examined, including those where it named nothing. A concern must sit in an area its sources covered.
- `standing` is `open`, `confirmed` or `rejected`. Explain a rejection in `note`.
- IDs are unique and use ASCII letters, digits, hyphens or underscores.

Only separate sources covering the whole scope enter the estimate. It needs three after pooling AI, with at least two people. Concerns outside the scope and rejected concerns are shown but not counted. The estimate is the bias-corrected Chao2 lower bound, developed to estimate unseen species from repeated surveys. It assumes separate surveys of the same ground. With three to five sources it is rough. It usually runs low and sometimes overshoots.
