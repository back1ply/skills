# Determinism, tests and performance

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), sections 8 and 9. Numbers are the author's, per the article (2026).

## Contents
- Deterministic simulation
- Determinism traps
- Running tests
- Saves
- Measure, never guess
- How to measure so numbers mean something
- Seed noise
- Record what didn't help

## Deterministic simulation
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=8.%20Determinism%20and%20tests
- All gameplay randomness goes through seeded generators. Rendering may use plain random; gameplay never.
- Pay-off: same world in, same end out; a failure is real, not "flaky"; runs can be fingerprinted and compared; bugs can be replayed.

## Determinism traps
- **A new roll in the middle of a sequence** shifts everything after it ("suddenly every character is different"). New rolls go at the end or get their own generator.
- **State that survives "new game"** (a module's timer kept last game's weather). Give each module a reset hook; one test plays a busy game, starts two new games, and fails if they differ.
- **Copies of the game loop** in tests and tools: a change passed on the old rule. One step function; tests and tools call it.
- **Hand-kept second lists** (saved fields, settings, network events) drift. One table the code reads; a test fails if something's missing.

## Running tests
- Run the tests that cover the change, not all of them every time: rendering-only changes get none, gameplay changes get theirs, the full suite runs once at session end.
- Make every test independent, then run the suite in parallel (four windows ≈ a quarter of the time).

## Saves
- Keep real save files from every save format in the repo, plus a test that loads them all. Never delete an old format's saves.
- A change that would load an old save wrong gets a migration step, not a refusal.

## Measure, never guess
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=9.%20Performance
- No fps target; instead every change that adds geometry, draw calls or shader work reports its cost before and after, plus worst frames. Expensive things get cheaper or optional.
- Measure first, then pick the fix. A 350 ms stutter on arriving somewhere had many plausible suspects; a frame trace showed game code idle and the driver compiling shaders, caused by 16-bit bone indices where the shader expected floats. One type change fixed it.

## How to measure so numbers mean something
- **Interleave A and B** at a fixed resolution, not "old this morning, new this afternoon".
- **Real GPU.** An agent's preview browser on the integrated chip gives jumpy numbers.
- **Worst frames**, not the average: players feel the 200 ms hitch.
- **First-time costs need a fresh profile**: with shader caching a stutter showed in 2 of 24 runs; with a fresh profile per run, 12 of 12.
- **Arriving and staying are different measurements** (33 ms/frame while 50 models were being built, 1.7 ms once built).
- **Pace benches by the clock**, not frame counts ("60 frames = 1 s" on a 240 Hz monitor covered a quarter of the route).
- **Hand-pushed frames can outrun the GPU** (4x the stutters of screen-paced frames).
- Don't trust one number, or a PC with something else running. Ask first.

## Seed noise
- Two long simulation runs with different seeds came out more than 2x apart. Two runs before and two after can't show anything smaller than that.
- **Noise yardstick**: make runs repeatable by seed, then add one single extra random roll at a set moment and nothing else. If a change's effect is smaller than that nudge, the change didn't cause it.
- A bot that plays for hours (main loop, save/load, menus) and writes a journal finds slow balance drift no unit test can.

## Record what didn't help
- Write down failed optimisations (mesh simplification, an upscaler, a newer GPU API that was slower on both test cards); otherwise the next session spends a day rediscovering each.
