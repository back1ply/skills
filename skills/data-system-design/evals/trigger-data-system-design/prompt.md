---
description: Trigger test. This request should load the data-system-design skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

We're building a pipeline from our Postgres app database into the warehouse for a daily finance dashboard, and product is asking for it to be real-time. How should we design it so reruns and backfills are safe and finance can trust the numbers?
