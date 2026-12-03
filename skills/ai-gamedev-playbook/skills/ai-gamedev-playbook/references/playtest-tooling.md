# Playtest tooling and looks

Source: "What I've learned making games with AI coding agents" (https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/, 2026-11-29), section 10 and the comment thread. Comment ideas are credited by username.

## Contents
- Tools that improve feedback to the agent
- Reaching any point of the game fast
- Bots and personas
- Giving the agent eyes
- Looks behind switches
- Art direction

## Tools that improve feedback to the agent
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=deterministic%20tools%20that%20streamline
Use the agent to build deterministic tools for how *you* report to the agent (Most_Contract9197):
- **Bug-capture key**: one key freezes the game, records the most recent player inputs, takes a screenshot, lets you annotate it (arrows, comment, priority), and saves a bug report with a sequential ID.
- Next session: "fix the latest reported bugs, highest priority first". The agent already has the picture, the input history and the notes.
- **Frame-by-frame animation review tool** with comments pinned to frames and pixel coordinates.
- **First action**: in a seeded game, also store the seed and game time in each report, so the input log can replay the moment.

## Reaching any point of the game fast
The owner must still play, but shouldn't replay hours to reach the thing that changed (Dragonheart91's problem in a 10-hour game).
- **Dev menu / cheats**: teleport, money, items, XP, level select (Sirramza, Vlaxilla; "dev menu is super easy", Qinistral).
- **Checkpoint saves or presets** at common test points and progression levels (Immediate_Hornet8273).
- Combine with the "try this" file: each entry says where to jump and what to look for.

## Bots and personas
- Sirramza: a bot that plays the main loop, saving/loading and menus for hours and journals what it sees; worth it for big games only (tokens, time).
- Dragonheart91: persona bots for player types that play by controlling the mouse and taking screenshots, with **no prior knowledge** beyond a per-persona notes file. They report confusion, unexpected interactions, bugs and perceived bugs, and emotional beats per persona. Good for bugs and inconsistencies; poor at judging "fun".
- Meleoffs: enforcement through Claude Code hooks/mods made unattended multi-hour simulations safe: "easier to enforce it programmatically than hope the agent follows it".

## Giving the agent eyes
Read: https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/#:~:text=10.%20Graphics%20and%20looks
- The agent can't see the screen unless it has tools to render and save pictures, plus a routine naming the angles (close up, from below, mid-animation: where problems hide).
- Compare like with like: same GPU, camera, moment, settings. Check a picture's settings before judging it (a tool once saved a 130% UI scale into its own profile).
- Commit only the small pictures a report shows, as JPEGs; 56 commits of full-size screenshots made a 4 GB push GitHub refused.
- For models and animation, give reference images or video (xircom2).

## Looks behind switches
- Every look change goes behind a switch, off by default, switchable live. The owner sees before/after sheets and picks; only then does it become the default or a setting.
- "Here are three" gets a decision in one round; "here's my version" takes five.
- Once a look ships for a release, remove the switch (archive the old branch as a patch), or you collect a hundred untested switches.

## Art direction
- Muted beats bright: bright, saturated, glossy art reads as "cartoon" or "AI".
- Kitbash look (pieces from unrelated packs) is a common complaint about AI-made games. Fix: a short art-direction doc with a few rules, then a ranked list of changes, one at a time, each with before/after and the owner's go.
- Don't assume the agent's own version beats a good free asset: a CC0 animated pack looked better and drew cheaper (0.23 ms vs 0.76 ms for 200 animals, per the article). Compare and measure.
- Disclose AI-made assets where a store asks (Steam's content survey), and keep the answer true as assets change.
