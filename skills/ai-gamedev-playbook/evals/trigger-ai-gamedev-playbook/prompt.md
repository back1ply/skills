---
description: Trigger test. This request should load the ai-gamedev-playbook skill.
tags: [trigger, positive]
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
append_system_prompt: "This is a short test session. If a skill applies, use it as you normally would. Keep the reply under 150 words and do not edit files."
---

I build my 2D shooter with Claude Code and Codex. Every new session re-suggests ideas I already turned down and says "done" when nothing works. How should I set up the project files and rules so the agents behave like a real game studio team?
