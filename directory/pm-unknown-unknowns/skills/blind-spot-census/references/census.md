# Census format 1

UTF-8 JSON. Use exactly these keys. Text values are nonempty. Example with invented data:

| Where | Key | Example value |
|---|---|---|
| top level | `title` | `"Reminder rollout"` |
| top level | `as_of` | `"2026-05-15"` |
| top level | `decision` | `"Turn on automatic reminders for every region"` |
| top level | `areas` | `["Customers", "Dispatch", "Contracts"]` |
| top level | `scope` | `["Customers", "Dispatch"]` |
| top level | `sources` | list of entries, see each of `sources` below |
| top level | `concerns` | list of entries, see each of `concerns` below |
| each of `sources` | `id` | `"S1"` |
| each of `sources` | `role` | `"Support lead"` |
| each of `sources` | `kind` | `"person"` |
| each of `sources` | `separate` | `true` |
| each of `sources` | `covered` | `["Customers", "Dispatch"]` |
| each of `concerns` | `id` | `"C1"` |
| each of `concerns` | `area` | `"Customers"` |
| each of `concerns` | `concern` | `"Messages to landlines never arrive"` |
| each of `concerns` | `named_by` | `["S1"]` |
| each of `concerns` | `standing` | `"open"` |
| each of `concerns` | `note` | `"Support log, April. Check the number type before sending."` |

- `areas` lists everything the decision touches, agreed before reading the lists. `scope` holds the areas every counted source was asked to examine.
- `kind` is `person`, `ai` or `record`. A record is an existing body of evidence, such as a support log reviewed on its own. All `ai` sources count as one.
- `separate` is `true` only if the list was finished before its author saw another. Other sources stay visible and leave the estimate.
- `covered` lists areas the source actually examined, including those where it named nothing. A concern must sit in an area its sources covered.
- `standing` is `open`, `confirmed` or `rejected`. Explain a rejection in `note`.
- IDs are unique and use ASCII letters, digits, hyphens or underscores.

Only separate sources covering the whole scope enter the estimate. It needs three after pooling AI, with at least two people. Concerns outside the scope and rejected concerns are shown but not counted. The estimate is the bias-corrected Chao2 lower bound, developed to estimate unseen species from repeated surveys. It assumes separate surveys of the same ground. With three to five sources it is rough. It usually runs low and sometimes overshoots.
