---
name: ai-gamedev-playbook
description: Directs AI coding agents through making a game the way a small studio would, with a short handover file as the agent's memory, a decisions and rejections log, proof instead of "done", deterministic simulation, playtest tooling (bots, dev menus, bug-capture keys), measured performance, release gates for many parallel agents, and the first ten minutes of play. Use when starting a game project with Claude Code, Codex or similar agents, writing or trimming a game's AGENTS.md or CLAUDE.md, an agent keeps re-proposing rejected ideas or reporting "done" without evidence, setting up playtests, a debug menu or a release gate, or auditing an existing AI-built game against these habits ("which of these do we already do?").
---

# AI game-dev playbook

Distilled from "What I've learned making games with AI coding agents" (u/Sirramza, a game developer since 2004, r/ClaudeGameDev, 2026-11-29) and its comment thread, plus 1 more: see Sources. Detail in `references/`:
[handover-and-memory.md](references/handover-and-memory.md) · [planning-and-prototyping.md](references/planning-and-prototyping.md) · [prompting-and-proof.md](references/prompting-and-proof.md) · [determinism-tests-performance.md](references/determinism-tests-performance.md) · [playtest-tooling.md](references/playtest-tooling.md) · [agents-git-and-code-health.md](references/agents-git-and-code-health.md)

## Core mental model
- **The owner directs, the agent engineers.** The owner keeps design, taste, difficulty philosophy, story, picking between options, and playing. The agent does all the engineering, proves its own work, says what it couldn't check, and asks only when a decision is really the owner's ([§1](https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=1.%20Your%20job%20and%20its%20job)).
- **The files are its only memory.** Each session starts knowing nothing, so whatever isn't written down is lost.
- **Every "done" is a claim that still needs evidence.** The agent reports what it believes and sounds just as sure when it's wrong ([§7](https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=7.%20Ask%20for%20proof)).
- **Adding things is cheap, so the risk flips** from "can we build it?" to "forty shallow systems and none of them fun". Deepen before adding.

## Workflow: audit an existing game project (what the thread converged on)
1. Read the project's handover, decision and status files, its build/test commands, and recent git log.
2. Go through the **Quick checks** below. Mark each one as done (cite the file or recipe), partly done, or missing.
3. Rank the gaps by what they save the owner: playtest time and repeated mistakes first.
4. Show the list. The owner accepts each item (with their own spec) or rejects it *with a reason*. Record rejections in the decision log. Never adopt items silently ([comment thread](https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=I%20just%20dumped%20this%20post)).

## Workflow: start a new game
1. One-page pitch, 3-5 **pillars plus what each rules out**, design rules drawn from players' complaints about the genre.
2. Prototype the scariest technical question first, with nothing else in it.
3. Give each phase an **exit test the owner checks** (play sessions, a benchmark, an error-free 30-minute session) and an out-of-scope list.
4. Hand off as a package: design doc, phased plan with "decisions made, don't reopen", kickoff prompt, handover file. See [planning-and-prototyping.md](references/planning-and-prototyping.md).

## Quick checks
| Look for | Reference |
|---|---|
| Always-read file is short: what the game is, how the owner works, hard rules; the rest is indexed and read on demand | handover-and-memory |
| Decision log **with rejections** in the owner's words; agent ideas go to an ideas file, not the build | handover-and-memory |
| Short status file (last ~10 items, stale lines deleted) separate from the rules | handover-and-memory |
| Traps-and-lessons list: one or two lines per mistake that cost a round of fixes | handover-and-memory |
| Routines (checklists) for repeated jobs, with "done" defined inside each one | handover-and-memory |
| All balance numbers in one tuning file; data separate from code; one file per system, talking through events | planning-and-prototyping |
| Bug fixes come with a test that fails on the old code; refactors come with matching state hashes | prompting-and-proof |
| All gameplay randomness seeded; each module has a reset hook; one shared step function for game, tests and tools | determinism-tests-performance |
| Perf changes report before/after **worst frames**, A/B interleaved, on the real GPU | determinism-tests-performance |
| Dev/cheat menu or saved checkpoints to reach any point fast; a key that files a bug report | playtest-tooling |
| A bot that plays long sessions and keeps a journal | playtest-tooling |
| Agent commits, never pushes; files staged by name; one agent per file set | agents-git-and-code-health |
| A release script blocks features awaiting the owner's approval (recorded in commit trailers), even when told to ship | agents-git-and-code-health |
| A recurring class of bug report has a triage file of known causes, checked before any code changes | prompting-and-proof |
| Someone new has played the first ten minutes cold, and the game teaches the goal first | playtest-tooling |

## Rules of thumb
- Write the split down literally: "Ask when a design decision is theirs (looks, balance philosophy, lore, what goes in). Do the obvious engineering yourself."
- Only the owner makes rules, in their own words, narrow at first. An agent that writes its own rules turns "use the blue button" into "the owner hates red".
- Prompts have five parts: what's wrong, where it was seen, what done looks like, what not to touch, how to prove it. Add "find out why before changing anything".
- Treat AI review findings as hypotheses to reproduce: one review of a live game listed 20 "critical" bugs and none were real ([idle-RPG post](https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/#:~:text=6.%20Things%20Claude%20still%20struggles%20with)).
- Give a theory as a question ("I think it might be the shadows, measure it"), never as a fact.
- A test that fails outside the change: stop and report it. Don't edit the test, and don't fix unrelated code in passing.
- Read a check's last line, not only its exit code. A bench must prove it measured the thing (count what it exercised).
- Look changes go behind a switch that is off by default, with option sheets ("here are three"), and the owner picks.
- Enforce with tooling (linters, hooks, gates) rather than hoping prompts are followed (comment thread).
- Never let the agent get around download protection or bot checks; it gives the owner the link instead.
- Read the licence inside each asset file, not the site's summary. Sellable games use permissive licences only.

## Known gaps
- The post is text only: no screenshots, benchmarks or sample files beyond the handover skeleton (kept in handover-and-memory.md).
- The numbers (a 350 ms stutter, 0.23 vs 0.76 ms, 10× hot loops) are the author's own measurements, per the article (2026). The JavaScript numbers come from a browser engine.
- Several comments were cut off on the page; replies are flattened and their nesting is lost.
- The author says the post was later updated with another user's advice; the update isn't marked in the text.

## Sources
| Article | Author / site | Date | Used for |
|---|---|---|---|
| [What I've learned making games with AI coding agents](https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/) | u/Sirramza (Ramza Engine), r/ClaudeGameDev, plus commenters | 2026-11-29 | Everything; comments for playtest tooling, audit workflow, review gates |
| [My idle RPG went from 600 to 1800+ daily players in three weeks](https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/) | u/SushiMasterPro (DragonScape Idle), r/ClaudeGameDev, plus commenters | 2026-11-29 | Triage skills for recurring reports, the release gate, tester-only features, memory upkeep, review false positives; comments for the first ten minutes |
