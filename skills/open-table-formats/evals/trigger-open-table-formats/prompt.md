---
description: Trigger test. This request should load the open-table-formats skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

Our Iceberg table gets a CDC MERGE every 5 minutes plus a nightly compaction job, and both keep failing with commit conflicts. Reads on the table have also slowed down over the past month. How should we set this up?
