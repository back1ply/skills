# Prompting and proof

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), sections 6 and 7; "Recurring problem classes" and the review numbers come from u/SushiMasterPro's idle-RPG post (https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/, 2026-11-29). Details are as the posts describe them.

## Contents
- The five-part prompt
- Example pairs
- Standing lines
- Proof by kind of change
- Tests that lie
- Recurring problem classes
- Distrust agreement

## The five-part prompt
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=6.%20How%20I%20prompt
1. What's wrong (or what you want).
2. Where you saw it (level, minute, screenshot with an arrow).
3. What done looks like.
4. What not to touch.
5. How to prove it.

## Example pairs
- **Bug**: not "combat feels off", but "in level 3 the ranged enemies walk into melee range instead of shooting (screenshot, ~2 min in). **Find out why before changing anything.** Done = a test that plays that fight out, shows they keep distance, and fails on the current code. Don't touch melee enemies." Left alone, the agent patches the first plausible cause.
- **Performance**: "Walking into area 2 stutters ~0.5 s. Measure first: which frame, what it spent time on. Name the cause before choosing a fix. Worst frames before and after, on the real GPU."
- **Looks**: "Trees look like plastic; I want dry and dusty. Behind a switch, off by default; three options on one sheet, same camera, day and dusk, close and far. I'll pick. Tell me each one's frame cost."
- **Design**: "Draft a design doc for crafting: what you make, where materials come from, what it replaces. Reuse existing hooks; no new mechanic if one works. Open questions at the end. Don't build yet."
- **After a play session**: hand over a numbered list; the standing order is do all of it, one at a time, report by number. Otherwise item 7 vanishes.

## Standing lines
- "Say which tests ran and what they gave."
- "Say what you couldn't check."
- "If it didn't reproduce on your machine, say so. Don't guess at a fix."
- "If it's my decision, ask me."
- "Change only that part." (A request for a shorter handle produced a whole new model.)
- Give theories as questions: "I think it might be the shadows, measure it" gets the truth; "it's the shadows, fix them" gets a shadow change and a confident report.

## Proof by kind of change
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=7.%20Ask%20for%20proof
| Change | Evidence |
|---|---|
| Bug fix | A test that reproduces the bug, fails on the old code, passes on the new. Can't make old code fail = hasn't found the bug |
| Refactor meant to change nothing | Fingerprints: hash every test's final world state before and after; all must match. Same for drawing (every body, every pose) |
| Anything visual | Before/after pictures the agent made **and looked at**; the owner looks too (floating parts, seams, mirrored hands, low-angle clipping) |
| Performance | Before/after numbers, same method, worst frames included |
| Tools and checks | The final verdict line, every time |
| "It works in the game" | First prove the game tested is the one on disk (a built-in browser once served scripts twelve versions old; read the version number first) |

- Proving the old code fails while other agents share the folder: **never `git stash`** (it takes their work). Copy the fix aside, restore the old file, run the test, put the fix back, check the diff.

## Tests that lie
- **Faked outcomes hide consequences.** A 1-v-1 test set the opponent's health to zero and passed; in the game the first hit pulled every nearby ally in. Play fights out in tests and count who did what.
- **Tests can check the wrong thing.** When a deliberate change breaks one, rewrite it to check what the player experiences, and say so; don't delete it.
- **A failing test outside the change**: stop and tell the owner. Don't change the test, don't "fix" unrelated code. It may be a real bug or a test guarding a decision the agent doesn't know.
- From the comments: "test your testing", ask the agent what the tests are missing (Mirar).

## Recurring problem classes
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/#:~:text=1.%20Investigate%20before%20fixing
- When one kind of report keeps coming (lost items, lost progress, sync), the agent's reflex is to rewrite the critical system. Give that class its own skill instead.
- **Triage skill**: every known cause of that problem, written down, so the agent checks known causes before touching code. In the idle-RPG game, most "lost progress" reports turned out to involve no data loss at all.
- **Recovery rule**: compare against backups first, and only ever *add* missing progress, never overwrite existing progress.
- **Audit skill that remembers**: an investigation (e.g. what drives server cost) keeps a log of earlier findings and fixes, so each run starts where the last one ended.
- **First action**: the second time a class of bug report arrives, start its triage file.

## Distrust agreement
- A helper asked to check a theory tends to confirm it. A review claimed meshes had "5-6x the points they need"; measured, that held only comparing close-up with far LOD, and the gain was small. Ask for the measurement, not the opinion.
- Automated reviews over-report: one AI code review of the idle RPG listed 20 critical bugs, none of them real (per the post, 2026). Treat review findings as hypotheses to reproduce, not as a to-do list.
- Comment pattern (grimbelch): the working agent gets a pass/fail review from a separate, stronger model that reads the brief, goals, code and a blast-radius analysis. Commit only on pass; two more revision rounds, then summarise and ask the human. Three rounds gives room to self-correct without chasing dead ends. Long or complex items get a second reviewer, and both must pass.
