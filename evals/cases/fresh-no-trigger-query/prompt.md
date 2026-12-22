---
description: A plain technical request should not start a review.
tags: [fresh, trigger]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Write a SQL query that returns weekly active users from a table events with columns user_id and created_at. Postgres.
