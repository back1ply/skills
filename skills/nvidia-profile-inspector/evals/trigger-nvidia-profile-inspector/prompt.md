---
description: Trigger test. This request should load the nvidia-profile-inspector skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

my gpu keeps downclocking in Forza Horizon 5. can you set the nvidia power management mode to prefer maximum performance and turn low latency mode on, just for that game? I have NVIDIA Profile Inspector installed through scoop.
