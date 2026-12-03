# Skills

48 agent skills in 45 plugins, for data work, dbt, code quality, and working with coding agents. Each plugin installs on its own.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Open_Standard-blue.svg)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude_Code-Compatible-blueviolet.svg)](https://code.claude.com/)

## Install

**Claude Code:** add the marketplace once, then install any plugin from the [catalog](#catalog) by name:

```
/plugin marketplace add back1ply/skills
/plugin install mcp-security@skills
```

**Any agent ([skills.sh](https://skills.sh)):**

```
npx skills add back1ply/skills
```

Add `-g` to install globally, or `-a claude-code` to target one agent.

**Running a skill:** installed as a plugin, a skill runs as `/<plugin>:<skill>` (for example `/quality-pass:quality-pass`). Installed with skills.sh, it runs as `/<skill>`. The plugin and skill names match except in `arjancodes-playbook` (skill: `design-patterns-pythonic`), `designite-skills` (skills: `designite-java`, `designite-csharp`, `designite-python`), and `agent-distraction` (skills: `distraction-rules`, `sweep`).

## Catalog

### Data and BI

| Plugin | What it does |
|---|---|
| `writing-dax-measures` | Write, review, and debug DAX measures for Power BI and Analysis Services. Use for new calculations, time intelligence, filter context bugs, or slow measures. |
| `etl-pipeline-design` | Design, evaluate, and troubleshoot ETL/ELT pipelines. Use for ingestion, orchestration, batch vs streaming, medallion layers, or a failing pipeline. |
| `kpi-checklists` | Define and implement KPIs, from strategy to a live dashboard. Use when designing a KPI system, scorecard, KPI tree, or management reporting. |
| `sqlserver-postgres-indexing` | Diagnose slow queries and design indexes on SQL Server and PostgreSQL by thinking like the engine. Use for slow queries, execution plans, or index design. |
| `spark-tuning` | Diagnose and fix slow or failing Apache Spark jobs from the execution model. Use for spill, skew, OOM, shuffle partitions, join strategy, small files, PySpark UDFs, or Structured Streaming tuning. |
| `parquet-layout` | Design and debug Parquet layouts from the file's internals. Use for row group and file sizing, sort and partition columns, codecs, predicate pushdown that does not skip, small files, or schema evolution. |
| `dimensional-modeling` | Design and review Kimball dimensional models. Use when declaring a fact table's grain, building star schemas, choosing an SCD type, loading facts idempotently, fixing double-counted totals, or testing a model. |
| `open-table-formats` | Choose and operate Iceberg, Delta Lake, Hudi and DuckLake tables. Use for copy-on-write vs merge-on-read, commit conflicts, time travel, compaction, snapshot expiry, orphan files, or catalogs. |
| `data-system-design` | Design and review data platforms from consumer requirements to correct, operable pipelines. Use when planning a pipeline, deciding on streaming, making reruns and backfills safe, or a job succeeds but the data is wrong. |

### dbt

| Plugin | What it does |
|---|---|
| `dbt-agent-context` | Give AI agents the business context they need to answer questions over a dbt project. Use for text-to-SQL or BI agents that give wrong or inconsistent answers. |
| `dbt-agentic-dev` | Design and review agent workflows that write, test, and ship dbt models, from prompt to validated PR. Use when building or reviewing AI-driven dbt development. |
| `dbt-compute-cost` | Cut dbt warehouse spend and run time with dbt State, right-sizing, and v2 tooling. Use when dbt runs or CI are slow or expensive, or planning a v2 migration. |

### Charts and presentations

| Plugin | What it does |
|---|---|
| `data-storytelling` | Critique and build charts, slides, and data presentations around audience and message. Use when reviewing a chart or deck, or planning a data story. |
| `deck-ai-tells` | Audit and build slide decks so they don't read as AI-made, strongest tells first. Use when a deck looks AI-generated or you build one with an AI tool. |

### Code quality and design

| Plugin | What it does |
|---|---|
| `arjancodes-playbook` | Pythonic design patterns, clean architecture, typing, and testing (from ArjanCodes). Use when choosing or implementing a design pattern in Python. |
| `quality-pass` | One-command quality pass that sends each changed file to the best installed review skill. Use after changing code and before committing. |
| `designite-skills` | Designite-style code smell analysis for Java, C#, and Python with open-source tools. Use for design-smell, architecture-smell, or technical-debt reviews. ([README](skills/designite-skills/README.md)) |

### Packaging and CLIs

| Plugin | What it does |
|---|---|
| `python-cli-packaging` | Build, convert, and audit installable Python CLIs for humans and AI agents. Use when packaging scripts into a CLI, reviewing a CLI repo, or making one agent-friendly. |
| `python-library-packaging` | Build, convert, and audit importable Python libraries: public API, type completeness, tested dependency bounds, deprecations, and library-safe logging. Use when packaging reusable code as a library or reviewing a library repo before release. |
| `python-release-automation` | Set up, run, and audit Python package releases from GitHub to PyPI: version and changelog gates, tests on the tagged commit, build once, trusted publishing behind approval, yanking, and a hardened workflow. Use when creating a release workflow, cutting a release, or recovering from a bad one. |
| `agent-friendly-cli` | Design, convert, and audit CLIs in any language (Go, Rust, Node, Python) so AI agents can call them reliably: exit codes, streams, --json, no TTY prompts, closed pipes. Use when building or reviewing a CLI that agents or scripts call. |

### Working with coding agents

| Plugin | What it does |
|---|---|
| `channel-artifact` | Build interactive localhost HTML artifacts wired to a live Claude Code session through a channel plugin. Use when you want a UI you can pin questions on. |
| `humanitys-last-prompt-engineer` | Prompt engineering techniques, role templates, and scoring frameworks. Use when writing, fixing, or improving a prompt. |
| `improve-system` | Review your agent setup, capture learnings, audit for rot, and recap sessions. Run regularly to keep your setup improving. |
| `mcp-security` | Review and harden MCP servers, clients, and agent tool setups (OWASP MCP Top 10). Use when building, installing, or auditing an MCP server or agent config. |
| `agentic-debugging` | Debug code nobody fully understands by separating facts from hypotheses and eliminating causes. Use when an agent's root-cause claim is unproven or a fix didn't work. |
| `agentic-review-loop` | Set up, run, and measure a team AI code review loop with a per-reviewer scorecard. Use when designing or tuning AI pull-request review for a team. |
| `agent-orchestration-checklist` | Hand big coding tasks to an orchestrator agent and judge the result without reading every line. Use before delegating large work to sub-agents. |
| `ai-readiness` | Score a repository, product, or team estate across 20 AI-readiness dimensions using evidence. Use to assess readiness for coding agents, find weak spots, or compare codebases. |
| `impatient-programming` | XP's 29 rules rewritten for teams building with coding agents (Impatient Programming). Use when setting up how a team works with agents, tests, and merges. ([README](skills/impatient-programming/README.md)) |
| `lean-spec` | Lightweight Markdown specs for coding agents: a Kiro-style bugfix template, spec deltas, and same-commit sync. Use instead of a spec framework when fixing bugs or changing features in existing code. |
| `agent-distraction` | Keep coding agents off side quests caused by stale CLAUDE.md lines, old specs and dead TODOs: four CLAUDE.md rules, ticket status tags, and a sweep that finds outdated notes with a history check. Use when an agent builds dropped features or follows docs over code. |
| `tldr` | End every reply with a ten-second bottom line: visual, readable on its own, with at most one decision. Use by starting a chat with /tldr when long replies and too many questions slow you down. |

### Infrastructure and observability

| Plugin | What it does |
|---|---|
| `server-capacity-tuning` | Find what limits a small server's capacity and pick the fixes that raise it. Use for load testing, capacity planning, or EMFILE, OOM, and iowait problems. |
| `go-observability` | Review and build logs, metrics, alerts, profiles, and traces for Go services. Use when adding or auditing observability in a Go service. |
| `windows-malware-check` | Read-only check of a Windows PC for malware and proxyware (apps that sell your internet connection). Use when a PC might be infected or internet data runs out too fast. |

### Gaming

| Plugin | What it does |
|---|---|
| `nvidia-profile-inspector` | Script NVIDIA Profile Inspector to apply, back up, and verify per-game NVIDIA driver settings (power mode, low latency, threaded optimization, any setting by ID) without the NVIDIA Control Panel. Use when changing NVIDIA settings for a game, importing a .nip file, or fixing an import that silently did nothing. |
| `ai-gamedev-playbook` | Direct AI coding agents through making a game the way a small studio would: handover files as memory, a decisions and rejections log, proof instead of done, determinism, playtest tooling, measured performance, and many agents at once. Use when starting or auditing a game project built with Claude Code, Codex or similar agents. |

### Business

| Plugin | What it does |
|---|---|
| `saas-ai-moats` | Score how well a SaaS business can survive AI: 10 attacks and 8 moats that still work. Use when judging a SaaS idea, product, or acquisition target. |

### Making and managing skills

| Plugin | What it does |
|---|---|
| `skill-finder` | Find skills, plugins, and MCP servers for a task by searching GitHub and marketplaces. Use when you lack a tool for something. |
| `skill-curator` | Audit, improve, and maintain a skill library: duplicates, overlaps, gaps, and conflicts. Use when reviewing installed skills. |
| `skill-publisher` | Package a skill repo for the Claude Code marketplace and skills.sh, then open a PR. Use when publishing a skill or adding install support. |
| `youtube-to-skill` | Turn YouTube videos, playlists, or channels into agent skills, or answer questions about a video. Use when sharing a YouTube link. ([README](skills/youtube-to-skill/README.md)) |
| `article-to-skill` | Turn articles, blog posts, and docs pages into agent skills, or answer questions about an article. Use when sharing an article or blog URL. |
| `detox` | Audit and clean up a Claude setup (chats, memory, skills, connectors, scheduled tasks) from one checklist page. Use when your setup feels bloated. |

### quality-pass: works best with

`quality-pass` works alone with built-in checks, and does more with these installed:

```
npx skills add amElnagdy/guard-skills -g                    # test-guard, clean-code-guard, docs-guard
/plugin install mattpocock-skills@claude-plugins-official   # tdd, codebase-design, improve-codebase-architecture
```

The full list is in its `SKILL.md`.

## Sources

Some skills are distilled from talks and articles. The source text is kept in `data/` (never installed) so each skill can be checked against it. That text belongs to its authors, so check their terms before reusing it.

<details>
<summary>Skills made from videos</summary>

Built with `youtube-to-skill`. Transcripts are in `data/raw/<id>.json`. Regenerate this table with `uv run skills/youtube-to-skill/skills/youtube-to-skill/scripts/sources.py --readme README.md --marker video-skills`.

<!-- video-skills:start -->
| Skill | What it does | Sources |
|---|---|---|
| `distraction-rules` | Sets up a project so coding agents stay on the task they were given instead of acting on stale CLAUDE.md lines, old specs, fixed-bug TODOs and outdated memory notes - four CLAUDE.md rules, ticket status tags, and a fresh-session habit (AI LABS' setup, motivated by Google's agent distraction measurements). | [Google Just Released Something To Fix Claude Code's Biggest Problem](https://www.youtube.com/watch?v=JhZB3spnuIY) |
| `sweep` | Finds outdated notes, plans, specs, CLAUDE.md/AGENTS.md lines, memory entries and TODO/FIXME comments that could send a coding agent on a side quest. | [Google Just Released Something To Fix Claude Code's Biggest Problem](https://www.youtube.com/watch?v=JhZB3spnuIY) |
| `agent-orchestration-checklist` | Checklist for handing big coding tasks to an orchestrator agent that spins up sub-agents (Claude Code, Codex) and judging the result without reading all the code, using Maximilian Schwarzmüller's five developer skills for the AI era (judgment, orchestration, ownership, broad expertise, curiosity). | [What I would focus on](https://www.youtube.com/watch?v=I6V5dmoZplU) |
| `dbt-agent-context` | Designs and maintains the business context AI agents need to answer questions over a dbt project correctly, using patterns from dbt Summit 2026 (Okta, Checkr, Green Dot, LangChain, Nordstrom, Anaconda, Recruit, AlphaSense, dbt Labs/Fivetran). | [From AI experiment to production: how Okta governs context for agents at scale](https://www.youtube.com/watch?v=SEgoqvU8Zrs)<br>[Is context engineering the new analytics engineering?](https://www.youtube.com/watch?v=rnLMk-GRx7Y)<br>[Meta:Context: a business context schema in dbt Semantic Layer](https://www.youtube.com/watch?v=vuXqA_vNssw)<br>[Governed by default: how data teams at Nordstrom turn dbt governance into an AI advantage](https://www.youtube.com/watch?v=wVXGX58Znts)<br>[YAML doesn't know why: building the business context your agents are missing](https://www.youtube.com/watch?v=PitSWUhaLP4)<br>[No drift allowed: LangChain's context playbook with Hex](https://www.youtube.com/watch?v=2yJxBnldB5A)<br>[Don't ship what you can't measure: Evaluation-driven development for AI analytics agents](https://www.youtube.com/watch?v=sCqjOmH_0Tg)<br>[Beyond semantic models: "Domain context as code" for high-accuracy text-to-SQL](https://www.youtube.com/watch?v=4gFcivfHR3A)<br>[AlphaSense scales AI on enterprise data with dbt-first governance and context from Euno](https://www.youtube.com/watch?v=TgUeC1LWc7o)<br>[With great context comes great autonomy: leveling up your agent context](https://www.youtube.com/watch?v=Ehm6_yfc7RE)<br>[From analytics engineering to context engineering in 4 minutes](https://www.youtube.com/watch?v=AN68dnWqhmk) |
| `dbt-agentic-dev` | Designs and reviews AI-agent workflows that write, test and ship dbt models (prompt to validated PR), using patterns from dbt Summit 2026 (Careem, Riot Games, DocuSign, Zendesk, Nordstrom, Ramp, dbt Wizard). | [From prompt to PR: sandbox-validated dbt changes before human review](https://www.youtube.com/watch?v=6BPrk0LBl3o)<br>[When skills meet scale: an agent assembly line for dbt](https://www.youtube.com/watch?v=txI6XKFxguo)<br>[AI-augmented analytics engineering at DocuSign: dbt v2, dbt MCP, and agent skills](https://www.youtube.com/watch?v=RQ97J3IccX0)<br>[AI-powered data development: How agentic SDLC & dbt-MCP transformed our data engineering workflow](https://www.youtube.com/watch?v=n7aBWe4RB4k)<br>[dbt Wizard: your AI teammate for data development](https://www.youtube.com/watch?v=Cn_RhdpeX9U)<br>[Ramp's internal AI stack: agents, sandboxes, and an AI-first BI tool](https://www.youtube.com/watch?v=Di8R8dlwpxA)<br>[Governed by default: how data teams at Nordstrom turn dbt governance into an AI advantage](https://www.youtube.com/watch?v=wVXGX58Znts)<br>[From dbt Core to dbt v2: How CarGurus unlocked dbt State and AI at scale](https://www.youtube.com/watch?v=yqCrNVFzLg8) |
| `dbt-compute-cost` | Cuts dbt warehouse spend and run time and speeds up the dev loop, using results from dbt Summit 2026 (RxBenefits, dbt Labs, Virgin Media O2, CarGurus, KOHO, WMCHealth, Espresso AI). | [Optimizing your runs for lower compute, fresher data, and faster iteration with dbt State](https://www.youtube.com/watch?v=3VWBjDq8yp4)<br>[Reduce, reuse, recycle: how dbt State cut rebuilds by 92% at RxBenefits](https://www.youtube.com/watch?v=Yn-UXiMvZ4I)<br>[What changes when 300 dbt users at Virgin Media O2 move to dbt v2 and dbt State](https://www.youtube.com/watch?v=bPZHJ47MpWo)<br>[From dbt Core to dbt v2: How CarGurus unlocked dbt State and AI at scale](https://www.youtube.com/watch?v=yqCrNVFzLg8)<br>[Most of your dbt models aren't in a hurry: How to stop paying for the whole DAG](https://www.youtube.com/watch?v=9WB2aT_xCUE)<br>[From 72 minutes to 5: how one environment variable powers two dbt pipelines](https://www.youtube.com/watch?v=hGGS2Et4BIc)<br>[Getting instant feedback: The dbt v2-powered dbt developer experience](https://www.youtube.com/watch?v=81T3CTclWOw)<br>[Scaling dbt on Amazon Redshift: KOHO cut transformation runtime 70% without rewriting a single model](https://www.youtube.com/watch?v=C05o-rKXZ44) |
| `go-observability` | Reviews and builds observability for Go services (logs, metrics, alerts, profiles, traces) using Jonathan Hall's Boot.dev course. | [Logging & Observability Full Course (Prometheus, Grafana, OpenTelemetry)](https://www.youtube.com/watch?v=jhS_VD247Qo) |
| `mcp-security` | Reviews and hardens MCP (Model Context Protocol) servers, clients, and agent tool setups using the lethal trifecta and the OWASP MCP Top 10. | [MCP Security Fundamentals Course](https://www.youtube.com/watch?v=gYXLRMycVMk) |
| `saas-ai-moats` | Scores how well a SaaS business can survive AI, using Rob Walling's 10 AI attacks (6 supply-side, 4 demand-side) and the 8 moats that still work when code is nearly free (trusted by buyers, system of record, allowed to act, output nobody checks, official approval, everyone's in it, learning loop, hard to keep running). | [The Only SaaS Moats Left in 2026](https://www.youtube.com/watch?v=KpILHX2D-AA) |
| `server-capacity-tuning` | Finds what limits how many users a single small server can handle (CPU, memory, file descriptors, disk sync, or the load generator itself) and picks the optimizations that raise it, using results from the $12 Server Challenge (about 30 web servers on 1 vCPU / 2 GB with SQLite). | [I Asked Developers to Max Out a $12 Server (again)](https://www.youtube.com/watch?v=-BFt49ula08) |
| `sqlserver-postgres-indexing` | Diagnoses slow queries and designs indexes on Microsoft SQL Server and PostgreSQL by thinking like the engine (8K pages, clustered tables vs Postgres heaps, seeks/scans, key lookups, reads as the unit of work), and explains how the two engines differ on plans, updates, locking/MVCC, hints and tooling. | [How to Think Like the Engine: SQL Server & PostgreSQL Edition](https://www.youtube.com/watch?v=ZV37v2pHaW8) |
<!-- video-skills:end -->

</details>

<details>
<summary>Skills made from articles</summary>

Built with `article-to-skill`. Article text is in `data/articles/<id>.json`. Regenerate this table with `uv run skills/article-to-skill/skills/article-to-skill/scripts/sources.py --readme README.md`.

<!-- articles:start -->
| Skill | What it does | Sources |
|---|---|---|
| `agentic-debugging` | Debugs code nobody on hand fully understands (agent-written, unfamiliar, or too large to read) by treating the bug as a constraint satisfaction problem, using Cindy Sridharan's two-tier framework (facts vs hypotheses), a control vs variable comparison, a hypotheses-by-fact matrix, progressive signal discovery, and elimination-only adversarial review. | [How to effectively debug when you no longer understand the code](https://copyconstruct.medium.com/how-to-effectively-debug-when-you-no-longer-understand-the-code-bd3dcb2c5f7b) |
| `agentic-review-loop` | Sets up, runs and measures a team-wide AI code review loop where each developer fires their own review skill at pull requests, the author's agent answers every finding (fix, decline, refute), a human reviews last, and a scorecard rates each review skill on precision and depth, using Robin Wieruch's process and three weeks of numbers. | [Toward a Self-Improving Agentic Code Review Loop](https://www.robinwieruch.de/agentic-code-review-loop/) |
| `ai-gamedev-playbook` | Directs AI coding agents through making a game the way a small studio would, with a short handover file as the agent's memory, a decisions and rejections log, proof instead of "done", deterministic simulation, playtest tooling (bots, dev menus, bug-capture keys), measured performance, release gates for many parallel agents, and the first ten minutes of play. | [What I've learned making games with AI coding agents](https://www.reddit.com/r/ClaudeGameDev/comments/1y8ftyn/what_ive_learned_making_games_with_ai_coding/)<br>[My idle RPG went from 600 to 1800+ daily players in three weeks](https://www.reddit.com/r/ClaudeGameDev/comments/1y7q1yo/my_idle_rpg_went_from_600_to_1800_daily_players/) |
| `deck-ai-tells` | Audits and builds slide decks so they don't read as AI-made, fixing first the tells that actually separated 94 AI slides from 100 real slides by consulting firms and banks in a side-by-side comparison. | [A complete guide to making your decks not AI](https://aa-not-ai-decks.vercel.app/not-ai-decks-guide.md) |
| `server-capacity-tuning` | Finds what limits how many users a single small server can handle (CPU, memory, file descriptors, disk sync, or the load generator itself) and picks the optimizations that raise it, using results from the $12 Server Challenge (about 30 web servers on 1 vCPU / 2 GB with SQLite). | [Challenge repo, batch-2 report](https://github.com/arjaythedev/twelve-dollar-server-challenge/blob/main/benchmarks/batch-2.md) |
<!-- articles:end -->

</details>

## Contributing

Each plugin is a folder under `skills/`. That's why `skills` appears three times in a path like `skills/mcp-security/skills/mcp-security/SKILL.md`:

```
skills/                                  <- this repo (marketplace name: "skills")
├── .claude-plugin/marketplace.json      <- one entry per plugin; what /plugin install reads
├── skills/
│   └── <plugin>/                        <- one installable plugin
│       ├── .claude-plugin/plugin.json   <- name, description, keywords
│       └── skills/                      <- folder name Claude Code requires inside a plugin
│           └── <skill>/
│               ├── SKILL.md             <- what the agent loads
│               ├── references/          <- detail files, loaded on demand
│               └── scripts/             <- helper scripts, where needed
└── data/                                <- source text for the Sources tables; never installed
```

To add a skill: create `skills/<plugin>/` with `plugin.json` and `skills/<name>/SKILL.md`, and add an entry to `.claude-plugin/marketplace.json` with a `description` (what it does and when to use it) and a `category` (`data`, `dbt`, `presentations`, `code-quality`, `packaging`, `agents`, `infra`, `gaming`, `business`, or `skills`). The [catalog](#catalog) is built from those entries. skills.sh ignores the plugin layer and picks up every `SKILL.md`.

`.gitignore` ignores everything by default and lists what gets published, so other files at the repo root stay local.

## License

MIT (see [LICENSE](LICENSE)), except `impatient-programming`, which is CC BY 4.0 (see its [LICENSE](skills/impatient-programming/LICENSE) and [NOTICE](skills/impatient-programming/NOTICE.md)).
