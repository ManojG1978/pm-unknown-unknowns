---
description: Missing records hide whether a target was met.
tags: [fresh, decision, arithmetic]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Clinic booking app. We texted a reminder to 600 patients and left another 600 alone, picked at random. The deal with the clinics was to roll out if missed visits fell by 4 points or more. Without the text, 120 of 600 missed. With it, 72 of 540 missed, so 13% against 20%. The other 60 texted patients went to a site whose records have not synced. Complaints were 6 on each side. Do we roll out on Monday?
