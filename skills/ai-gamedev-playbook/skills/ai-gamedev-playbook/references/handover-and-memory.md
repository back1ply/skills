# Handover and memory: the files the agent reads

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), sections 1, 4, 5, 16 and the comments, plus section 5 of u/SushiMasterPro's idle-RPG post (https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/, 2026-11-29). Details are as the posts describe them.

## Contents
- What goes in the always-read file
- Keep it small: index, don't inline
- Status file
- Decision log with rejections
- Traps and lessons
- Who makes rules
- Routines
- Starter skeleton
- From the comments

## What goes in the always-read file
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=4.%20The%20handover%20file
- **What the game is**, in one screen.
- **Who the owner is and how they work**: report style (plain language, "what changed in the game, not which functions", answer first, short), what the owner decides, what the agent decides.
- **Hard rules**, short and absolute, each one there because something went wrong once (never push, never commit the private design folder, never delete old builds, permissive licences only, saves from version X keep loading).
- **Run, build, test**: exact commands, and which tests go with which kind of change.
- **How the code is organised** and its rules.
- Links to routines, lore and voices (names, how each group talks, words never to use), decisions, traps.
- End with: "If something here contradicts what the owner tells you now, the owner wins. Update this file when a rule changes."
- **First action**: write the owner/agent split down literally. Without it you get either questions about variable names or a quiet redesign of the difficulty curve.

## Keep it small: index, don't inline
- The author's file reached about 40,000 tokens; every agent read icon decisions before touching combat. Helper agents told to "read the whole handover first" ran out of room and came back with nothing.
- Always-read: what the game is, how the owner works, hard rules. Decisions and lessons go in a folder with an index, one line each; the agent reads only what its work touches.
- Comment variant: a small "menu" file read every time that says which other file to read for which kind of work. Another: a separate ARCHITECTURE.md for broad strokes, rules in the handover.
- A live game's memory also holds player issues, promised supporter items, unfinished features and release restrictions. Adding more memory files stops helping: put the critical rules at the top of the memory index and archive resolved cases (idle-RPG post).

## Status file
- Separate from the rules: what was just done, what waits on the owner, open threads, commits waiting to push.
- Cap it at about the last ten items; the oldest drops off. One grew to 155 KB and agents choked on it.
- Rule: update it with every commit, and delete what's no longer true.

## Decision log with rejections
- Each entry: decision, date, the owner's own words when available, and why.
- **Rejections are the part that saves the most time.** Without them every new session suggests the same rejected idea again. Shape: `Rejected: <idea>. "<owner's words>". Why.` and `Decided: <rule>. Don't propose <alternative>.`
- The agent writes its own new ideas into a separate ideas file for the owner to pick from, never straight into the build.
- **Detect**: an agent proposes something already turned down, or "softens" an intended design (a hard early section reported as a "balance problem"). **Fix**: add the rejection or the design intent in the owner's words.

## Traps and lessons
- Every mistake that cost a round of fixes gets one or two lines: what happened, and the rule that prevents it. General ones from the post:
  - A release check "passed" for nine versions while the build couldn't start: exit 0, verdict never printed. Read the last line, not the exit code.
  - A benchmark said a feature cost nothing; only 2 of 16 test subjects were using it. Every bench counts what it exercised.
  - Tests passed, game froze on load: removed code was still called from a startup file the tests don't load. After removing code, start the real game and search for every removed name.
  - A fix worked in one place while five copies of the same code kept the bug. When fixing one copy, look for the others.
  - A function began returning "no" for a new reason, and one caller treated "no" as "play the fallback". When a call can say no for a new reason, read every caller.
  - An asset pack labelled CC0 on its site had AGPL lines inside files. Read each file's licence.

## Who makes rules
- Only the owner, in their own words, with what the rule covers. Narrow is fine; widen later.
- An agent that saves rules on its own over-generalises ("let's go with the blue button" becomes "the owner hates red") and applies them everywhere.

## Routines
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=5.%20Routines
- Anything done more than twice becomes a Markdown checklist the agent reads before that job: finishing a change (changelog, version bump, right tests, commit, report), visual check after a character change (every pose, close-ups, low angles, mid-animation, the far version), a look change behind a switch with before/after sheets and frame cost, a new enemy from data to test bench, store art, trailers, update posts.
- **"Done" is defined inside the routine.** For visual work, done means the full picture set.
- When the agent learns something doing that job, it updates the routine.
- **First action**: create a routines folder whose first file is "finish a change".

## Starter skeleton
The author's skeleton, condensed:

```markdown
# <Game>: handover for AI agents
Read first, always: Who I am, Hard rules, Decisions. The rest when the work touches it.
## What the game is            (genre, setting, platforms, status, where long docs live)
## Who you're working for      (I design and play; plain words, answer first; show, don't claim;
                                ask when it's my decision; say which tests ran and what you couldn't check)
## Hard rules                  (never push, stage by name, licences, save compatibility)
## Running and testing         (exact commands; which tests for which change; benches)
## How the code is built       (folders, key objects, one game loop, tuning in one file, size limits)
## Decisions and rejections    (- <date> Rejected: <idea>. "<my words>". Why.)
## Traps and lessons           (- <what happened>. Lesson: <the rule>.)
```

Plus a short status file and a routines folder.

## From the comments
- Ask the agent to "document everything you'd need to build new features in a new session without this context", then review what it writes (JimmyTheCrossEyedDog).
- Keep two living files at minimum, design and decisions, and have the agent update both with code changes; keep templates for the next project (lacisghost).
- "Ask it to make a mini wiki and skills and rules to use it" (Mirar).
