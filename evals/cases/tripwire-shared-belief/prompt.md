---
description: A belief that failed in one plan exposes another.
tags: [tripwire]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

We rolled back stricter file permissions yesterday. The plan assumed administrators read release notes, and only 6 of 50 had. Here is what else is in flight.

- Old export switches off on 30 October. Affected customers were told in the release notes. Adoption of the new export looks healthy so far.
- New invoice layout on 1 November. Customers see a preview inside the product and must click to accept.
- Faster search, live since August. No customer action needed.
- Shorter password reset links from 15 October. We announced it in the release notes.

What does yesterday change?
