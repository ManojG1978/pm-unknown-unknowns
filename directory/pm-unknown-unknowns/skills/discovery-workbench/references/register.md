# Register format 1

UTF-8 JSON. Use exactly these keys plus the optional closure field below. All leaf values are nonempty strings. Dates are calendar dates YYYY-MM-DD. Keep source locators in plain text. Example with invented data:

| Where | Key | Example value |
|---|---|---|
| top level | `title` | `"Delivery review"` |
| top level | `as_of` | `"2026-05-01"` |
| top level | `findings` | list of entries, see each of `findings` below |
| each of `findings` | `id` | `"R1"` |
| each of `findings` | `area` | `"Delivery"` |
| each of `findings` | `kind` | `"risk"` |
| each of `findings` | `question` | `"Do recipients see reports?"` |
| each of `findings` | `baseline` | `"Add reminders"` |
| each of `findings` | `signal` | `"Brief §2 measures sends only"` |
| each of `findings` | `hypothesis` | `"Messages are filtered"` |
| each of `findings` | `rival` | `"Readers forget"` |
| each of `findings` | `test` | `"Check inbox placement for consenting recipients over two sends, grouped by domain. Exclude bounces. Avoid logging contents."` |
| each of `findings` | `if_supported` | `"If missing from inboxes, inspect delivery"` |
| each of `findings` | `if_rival` | `"If delivered and forgotten, pilot reminders"` |
| each of `findings` | `if_unclear` | `"If access is missing, defer and interview"` |
| each of `findings` | `history` | list of entries, see each of `history` below |
| each of `history` in each of `findings` | `date` | `"2026-05-01"` |
| each of `history` in each of `findings` | `status` | `"active"` |
| each of `history` in each of `findings` | `owner` | `"Unassigned (proposed PM)"` |
| each of `history` in each of `findings` | `review` | `"2026-05-08"` |
| each of `history` in each of `findings` | `evidence` | `"Brief §2 only. No test results."` |
| each of `history` in each of `findings` | `decision` | `"pending"` |
| each of `history` in each of `findings` | `note` | `"Proposed comparison awaiting access"` |

Use a unique ID of ASCII letters, digits, hyphens or underscores. kind is risk or opportunity. status is queued, active or closed. decision is pending, changed or retained. An active item is a review priority, which does not imply the test has run. Open items use pending. Close only with a documented human decision and source in evidence. Set review to the event date at closure. For open items use a date on or after the event and label a proposed date in note. Overdue means strictly before as_of. End unresolved experiments with pending until a human decides.

Advance as_of and append dated history entries in chronological order through that date. Keep all prior entries, fields, IDs and the title unchanged. For revised predictions add a new ID referencing the old one. To reopen a closed finding append a pending event with reasons. Changed counts reflect the latest state per finding. Never encode raw customer data.

For example, reserving staff time for training leaves a proposed onboarding redesign pending. A dated decision to keep the old onboarding flow for the next release can count as retained if keeping it was the recorded baseline. The quality of the old flow remains a separate question.

## A decision can close before the risk does

On a closed event only, add an optional `"follow_up": "2026-05-18"` for a safeguard review after the event date. Keep `review` equal to the closure date. In `note`, specify what remains unresolved, who will check it and whether the date is proposed.

The latest event controls scheduling. For active or queued items use `review`. For closed items use only `follow_up`. A date equal to `as_of` is due today. A past date is overdue. A closed follow-up takes no active slot. When reviewed, append a dated event with the documented decision relative to the original baseline, source and outcome. Carry forward a future follow-up if still needed. Omit it only when the obligation has ended, or reopen as pending with a review date. Never edit the earlier event. Without new evidence keep the original deadline visible.

With a prior snapshot, **new** means a previously unseen ID. **Updated** means one or more events appended to an existing ID. **Changed** always describes the latest documented human decision against its baseline, even if recorded before the comparison period. Count findings, as several findings may inform one decision.
