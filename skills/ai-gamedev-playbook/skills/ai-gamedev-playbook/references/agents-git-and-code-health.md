# Many agents, git and code health

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), sections 11-15; "A release gate the agent can't talk past" comes from u/SushiMasterPro's idle-RPG post (https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/, 2026-11-29). Numbers are the authors', per the posts (2026).

## Contents
- Sessions
- Parallel agents
- Helpers and review sessions
- Unattended runs
- Version control and shipping
- A release gate the agent can't talk past
- Code health rules
- Don'ts
- What it costs

## Sessions
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=13.%20Many%20agents%20at%20once
- One job per session; close it once committed. Every reply re-reads the conversation, so a days-long session costs more per reply and drifts.
- Before closing, "save what matters": preferences and decisions into the handover, lessons into routines.
- Pause at the next safe point, never mid-edit: commit the stage, or commit a short work-in-progress note (what works, what's half-done, what to do first).

## Parallel agents
- Never two agents on the same files. One agent's half-done edit can break another's test run; check what others are editing before a run, and ask that session instead of "fixing" its files.
- Version numbers collide: re-read the version right before bumping.
- A message to a busy agent waits until its current command ends (a long check held a "please pause" for over an hour).

## Helpers and review sessions
- Helpers get small, low-risk jobs: long test runs, searches, audits, screenshots. Features, models, rendering and real bug fixes stay with the main session on the strongest model. Review everything a helper produces (diff, proof, pictures).
- A helper's brief carries the rules and facts it needs, plus "keep a notes file as you go, print little, report even if you didn't finish". "Go read the big files first" doesn't work.
- **Review session**: when a build session runs out of room, a fresh one reviews instead of continuing: reads handover and status, git log and code, runs lint, tests and a screenshot, reports good and bad, and writes a better next prompt with the bugs folded in. It changes nothing.
- A second model gives an opinion not anchored on the first; review its work like anyone's.

## Unattended runs
- Give a budget: "until the plan is done or X% of weekly usage, whichever first"; "if something needs my input, save it for the morning and carry on with what you can".
- On a shared PC, test and bench windows start minimised, and every script gets a syntax check right before launch so no error box pops up.

## Version control and shipping
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=12.%20Version%20control
- Every game change: a player-facing changelog entry, a version bump and a commit. Tool-only changes: commit only.
- **The agent commits; the owner pushes**, after looking. Write it as a hard rule.
- Stage files by name: `git add -A` swept another session's half-done work into a commit, twice. No skipping hooks; no amending commits that may be pushed.
- Two logs: commit message = technical record; changelog = plain sentences for players, no file names. One script adds the entry and bumps the version everywhere.
- Builds only on request; never delete old builds; keep every version's zip for comparison.

## A release gate the agent can't talk past
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/#:~:text=3.%20Multiple%20Claude%20sessions
For several features in parallel (one worktree and branch each) shipped through one live game:
- **Release requirements live in commit trailers** (e.g. a line saying a change needs balance approval), so the gate reads them from git, not from anyone's memory.
- **A release script blocks** every feature whose approval is still missing. It holds even when the owner tells the agent "ship it": the agent can't override the gate by being helpful.
- **A deploy guard** refuses to publish a build older than the live one (a stale worktree can't roll the game back).
- These exist because something went wrong once; add the guard after the first incident, not the third.

## Code health rules
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=11.%20Code%20health
- Lint fails at 3,000 lines per file or 300 per function; a file within 100 lines of the limit is split before new features go in.
- Exact search-and-replace edits, never whole-file rewrites (rewrites quietly drop things). For many edits, a tool that applies all or none and refuses if an "old" text isn't found exactly once.
- Lint for real bugs only (unknown names, duplicate keys, unreachable code), zero errors before commit. Style rules are noise for an agent.
- One check per rule: a rule used on several paths lives in one function every path calls.
- Escape player text (names, chat) everywhere it reaches the page.
- JavaScript specifics, per the article: a hot loop inside a huge function ran ~10x slower than in a small helper; a closure stored per character kept 2.8 MB of creation scope alive; a `//` comment inside a one-line data entry swallows the rest; duplicate keys silently override.
- Long code doesn't go inline on the command line (`node -e "..."`): Windows Defender flagged two as a trojan. Checks live in script files.

## Don'ts
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=14.%20Things%20I
- Let it push, publish, post or send anything.
- Trust one benchmark run, or a bench that never proved it measured the thing.
- Accept "it works" without playing it or seeing pictures.
- Let it bring back rejected ideas, or soften the design to be helpful.
- Let it fix things "in passing", or change a test just to make it pass.
- Build features it suggests unasked; they go on the ideas list.
- Let it get around download protection or bot checks to fetch assets.
- Take a licence on faith: sellable games use CC0, CC-BY, MIT, BSD, Apache, zlib, OFL only; GPL tools for making assets are fine.

## What it costs
- Money (strongest model on big tasks); time, mostly review; and its mistakes arrive in the same confident tone as its successes.
- It agrees too easily, forgets everything unwritten, can't see or feel the game without built eyes, and defaults to generic, bright, safe output. "The good parts of my games came from me saying no."
