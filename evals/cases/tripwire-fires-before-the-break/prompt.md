---
description: A price cut needs a signal that moves before the loss.
tags: [tripwire, arithmetic]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We cut the price of our plan from 50 to 40 for everyone next Monday. We sell 100 a month today and expect 140. Existing customers can move to the new price as well. Billing publishes plan changes every Monday, and pausing the offer takes five working days. Finance closes the month three weeks after it ends. How will we know early enough if this was a mistake?
