---
description: Trigger test. This request should load the spark-tuning skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

My Spark job's join stage has 199 tasks that finish in about 20 seconds and one task that runs for 40 minutes, then dies with an executor OOM. Doubling executor memory didn't help. What is going on and how do I fix it?
