---
description: Trigger test. This near-miss request must not load the nvidia-profile-inspector skill.
tags: [trigger, negative]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

My NVIDIA driver crashes with a black screen whenever I alt-tab out of games. Should I do a clean install with DDU or just roll back to the previous driver version?
