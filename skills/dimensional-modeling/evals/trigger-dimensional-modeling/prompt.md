---
description: Trigger test. This request should load the dimensional-modeling skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

I'm designing a dbt mart for subscriptions. Customers switch plans mid-month, and finance wants revenue reported under the plan the customer had at the time of each charge. How should I model the customer and plan dimensions, and what grain should the fact table have?
