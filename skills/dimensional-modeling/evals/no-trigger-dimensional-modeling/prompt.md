---
description: Trigger test. This near-miss request must not load the dimensional-modeling skill.
tags: [trigger, negative]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

Write a SQL query that returns the top 5 customers by total spend from an orders table.
