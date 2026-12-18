# Register format 1

UTF-8 JSON. Use exactly these keys plus the optional closure field below. All leaf values are nonempty strings. Dates are calendar dates YYYY-MM-DD. Keep source locators in plain text. Example with invented data:

```json
{
  "title": "Delivery review",
  "as_of": "2026-05-01",
  "findings": [{
    "id": "R1",
    "area": "Delivery",
    "kind": "risk",
    "question": "Do recipients see reports?",
    "baseline": "Add reminders",
    "signal": "Brief §2 measures sends only",
    "hypothesis": "Messages are filtered",
    "rival": "Readers forget",
    "test": "Check inbox placement for consenting recipients over two sends, grouped by domain. Exclude bounces. Avoid logging contents.",
    "if_supported": "If missing from inboxes, inspect delivery",
    "if_rival": "If delivered and forgotten, pilot reminders",
    "if_unclear": "If access is missing, defer and interview",
    "history": [{
      "date": "2026-05-01",
      "status": "active",
      "owner": "Unassigned (proposed PM)",
      "review": "2026-05-08",
      "evidence": "Brief §2 only. No test results.",
      "decision": "pending",
      "note": "Proposed comparison awaiting access"
    }]
  }]
}
```

Use a unique ID of ASCII letters, digits, hyphens or underscores. kind is risk or opportunity. status is queued, active or closed. decision is pending, changed or retained. An active item is a review priority, which does not imply the test has run. Open items use pending. Close only with a documented human decision and source in evidence. Set review to the event date at closure. For open items use a date on or after the event and label a proposed date in note. Overdue means strictly before as_of. End unresolved experiments with pending until a human decides.

Advance as_of and append dated history entries in chronological order through that date. Keep all prior entries, fields, IDs and the title unchanged. For revised predictions add a new ID referencing the old one. To reopen a closed finding append a pending event with reasons. Changed counts reflect the latest state per finding. Never encode raw customer data.

For example, reserving staff time for training leaves a proposed onboarding redesign pending. A dated decision to keep the old onboarding flow for the next release can count as retained if keeping it was the recorded baseline. The quality of the old flow remains a separate question.

## A decision can close before the risk does

On a closed event only, add an optional `"follow_up": "2026-05-18"` for a safeguard review after the event date. Keep `review` equal to the closure date. In `note`, specify what remains unresolved, who will check it and whether the date is proposed. Earlier renderers reject the extra field. The current renderer accepts older snapshots unchanged.

The latest event controls scheduling. For active or queued items use `review`. For closed items use only `follow_up`. A date equal to `as_of` is due today. A past date is overdue. A closed follow-up takes no active slot. When reviewed, append a dated event with the documented decision relative to the original baseline, source and outcome. Carry forward a future follow-up if still needed. Omit it only when the obligation has ended, or reopen as pending with a review date. Never edit the earlier event. Without new evidence keep the original deadline visible.

With a prior snapshot, **new** means a previously unseen ID. **Updated** means one or more events appended to an existing ID. **Changed** always describes the latest documented human decision against its baseline, even if recorded before the comparison period. Count findings, as several findings may inform one decision.
