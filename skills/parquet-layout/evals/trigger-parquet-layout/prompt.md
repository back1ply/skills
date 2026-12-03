---
description: Trigger test. This request should load the parquet-layout skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

We filter a 2 TB Parquet events dataset by user_id, but queries still read almost every row group. A daily job writes the files with 256 MB row groups and no particular ordering. How should we change the file layout so predicate pushdown actually skips data?
