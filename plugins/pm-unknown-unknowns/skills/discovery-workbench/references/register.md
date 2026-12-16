# Register format 1

UTF-8 JSON. Use exactly these keys. All leaf values are nonempty strings. Dates are calendar dates YYYY-MM-DD. Keep source locators in plain text. Example with invented data:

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
