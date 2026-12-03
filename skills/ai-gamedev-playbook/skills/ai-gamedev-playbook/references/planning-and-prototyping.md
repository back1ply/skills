# Planning and prototyping

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), sections 2 and 3. Details are as the post describes them.

## Contents
- Before any code
- Structures agents are good with
- Grow in rings
- "Only one" assumptions
- New game: concept to rules
- Prototype the scary part
- Exit tests and out-of-scope lists
- Hand-off package
- Stages, priorities, hard requirements

## Before any code
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=2.%20Planning%20the%20game
- **One-page pitch**: what the player does minute to minute, over hours, and what makes it different. The agent comes back to it whenever it must make a call.
- **Pillars and what they rule out**, e.g. "no grinding: every upgrade is found, never bought". One sentence kills dozens of suggestions in advance.
- **Short design doc per system, before it's built**: ask for a draft with open questions at the end, answer them, then say "build it". The decisions are what matter: numbers, edge cases, failure behaviour.

## Structures agents are good with
The post says this matters more than the engine.
- All balance numbers in **one tuning file**, never inline (findable, tweakable, showable in a debug panel).
- **Data separate from code**: items, enemies, levels, dialogue in data files.
- **One file per system, talking through events** (`enemy_hit`; audio, effects and UI listen). Small focused files suit agents.
- Every player action as a **validated command** in one place; replays, undo and networking get easier.
- **Seeded randomness** from the start.
- A **versioned save format** from day one.

## Grow in rings
- One tiny loop end to end first (move, act, win or lose), then deepen it, then add the next system.
- Rule: **deepen before adding.** The agent will happily give you many shallow systems; players complain about exactly that.

## "Only one" assumptions
- Code written when there was one level, one player or one currency keeps assuming it later.
- **Fix**: tell the agent early which "only one" won't stay that way; the author's linter fails on the first instance's name used as a default.

## New game: concept to rules
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=3.%20Starting%20a%20new%20game
- Mash up a concept ("the best things in a few old games I loved, built today").
- Have the agent research what players loved about the genre and what they keep complaining about (reviews, forums). Turn complaints into **design rules no stage may break**, e.g. "Nothing pops into existence in front of a player", "Loot depends on the place and container, never the player's level", "Every survival detail can be turned off".

## Prototype the scary part
- Before features, answer the question that scares you with a throwaway tech prototype ("can a browser engine run a real horde?" measured hundreds to thousands of enemies). For a space-combat idea, phase 0 is a grey-box dogfight and nothing else.

## Exit tests and out-of-scope lists
- Each phase gets an exit test **the owner checks, not the agent**. Example: "I play three 10-minute dogfights with mouse and three with gamepad and say the flying is fun; the benchmark holds 60 fps with about 150 AI ships; no console errors in a 30-minute session."
- Plus an out-of-scope list (no missions, menus, story or final art in phase 0) so the agent doesn't build a main menu.

## Hand-off package
- When an idea becomes a project it gets its own folder: design doc, phased plan with a "decisions already made, don't reopen" section, a kickoff prompt for a fresh session, a short handover file.
- Kickoff prompt ends with: confirm three things in one message before writing code: the project layout, the exact files to copy from the other game, the version scheme.
- "Copy only the listed pieces, never fork it, never touch the old project."

## Stages, priorities, hard requirements
- Long plans in numbered stages; each stage is its own version, commit and short report with pictures.
- After each stage, a new entry at the top of a **"try this" file**: what to press, what to look for, what question it answers. Some stages are **stop-and-play points**: nothing after them starts until the owner has played.
- State priorities in order (e.g. features, then looks, then performance, balance last), or the agent tunes numbers you'll change anyway.
- Put hard requirements in from line one: co-op host authority from the first system, a save-then-load test per system, every new system switchable off so old benchmarks still run the same.
