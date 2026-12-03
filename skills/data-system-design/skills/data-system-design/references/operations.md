# Operating a data system

## Contents

- [Validating logic and data](#validating-logic-and-data)
- [Check severity, ownership and cost](#check-severity-ownership-and-cost)
- [Triggers and the task graph](#triggers-and-the-task-graph)
- [Handling failure](#handling-failure)
- [Parallelism limits](#parallelism-limits)
- [Observability](#observability)
- [Shipping changes](#shipping-changes)
- [Permissions and credentials](#permissions-and-credentials)
- [Erasure](#erasure)
- [Budgeting](#budgeting)

## Validating logic and data

- Define each business rule (what counts as a "churned customer") **once**, in one shared place. Copies in each pipeline drift until nobody knows which is right.
- **Tests validate logic** before deploy: unit tests on logic, and a comparison of old vs new output on a fixed slice of history.
- **Data checks** run on every load:
  - Fixed checks for known failure shapes: not null, unique, accepted values, referential integrity, row count within bounds.
  - Statistical checks for failure modes you did not anticipate: compare a metric or distribution against its own history (volume drops, null-rate jumps, mean shifts).
- Place checks at the points where bad data can get in: at ingestion, and after any transformation that might duplicate or lose rows.

## Check severity, ownership and cost

- Give each check a severity: **critical** (stop the pipeline, do not publish), **warning** (publish, notify), **info** (record only). Treating everything the same either trains people to ignore alerts or buries real issues.
- Route failed rows to a **quarantine table** instead of dropping them, for debugging and as a measure of source health.
- Assign each check an **owner** and document **why** it exists; otherwise failures get ignored or land on whoever is on call.
- Match check frequency to how often the data can change or break: running more often burns compute, running less often lets problems sit unnoticed.

## Triggers and the task graph

- **Time-based** schedules know nothing about the data. If inputs land unpredictably, trigger on data arrival (sensors, events) instead.
- A file landing does not mean the batch is whole: wait for a completion signal (a success marker, a partition count, a source status) before processing.
- Depend on exactly what a task needs: extra dependencies delay it, missing ones let it run on incomplete data.
- Put the failure path in the graph: a failed critical check stops downstream tasks on purpose, not through a crash.

## Handling failure

- Retry transient failures with **exponential backoff and jitter**, so retries do not pile load on a struggling source.
- Set **timeouts** from observed run times, so a hung task fails and alerts instead of blocking the schedule.
- A **circuit breaker** on critical sources halts retries once failures repeat and hands over to a human.
- **Continue from the failure point:** rerun only the step that failed, reusing checkpoints or intermediate outputs, instead of recomputing completed work.

## Parallelism limits

- Running ready tasks in parallel shortens runs, but without limits a large fan-out (hundreds of partitions in a backfill) can swamp the orchestrator, the worker fleet and any shared database or API.
- Cap concurrency at several levels (per DAG, per task, globally), and give each shared system (a database, an API) a **pool** with a fixed number of slots.
- Separate workloads whose resource profiles or dependencies differ (own queues, containers or environments); a single heavy task or a dependency bump should never take down unrelated work.

## Observability

- Four primitives: **logs** (what happened), **monitoring** (system vs expectations), **alerts** (reach the right person), **tracing/lineage** (find the cause and the blast radius).
- Monitor the data, not just the jobs: rows in and out, null and duplicate rates, quarantined rows, freshness, on every run.
- Alert urgency follows downstream impact: the closer the data is to a business decision, the more urgent.
- When users find bad data before you do: flag the data as unreliable, correct it, publish what went wrong, and add a check that would catch it next time.

## Shipping changes

- Keep dev, staging and production fully separate: different infrastructure, credentials, config and datasets. Testing never touches production data.
- One automated path to production (CI/CD): pull request, tests, review, merge, staging, production. No manual one-off deploys.
- Your tests can only catch what your test data contains: keep it realistic as production changes, and masked, sampled and versioned.
- Roll out data changes in steps: run the new logic in shadow, have reviewers compare outputs, swap consumers atomically, and keep the old table to swap back.

## Permissions and credentials

- Decide access at design time on five levels: infrastructure, service, table, row, column. Retrofitting restrictions after granting wide access is slow and painful, and usually forced by an audit.
- Watch for reads that bypass table permissions (direct access to the underlying files or buckets).
- **Least privilege** for people and pipelines alike: a powerful pipeline credential is a large blast radius if leaked.
- Keep secrets out of code: store them in a secrets manager and read them at run time, which also lets one code base run unchanged across environments.
- Keep business-logic settings (thresholds, mappings) in versioned configuration next to the code, so every change is reviewed and reversible.

## Erasure

- Erasure (privacy requests, retention law) and immutability (raw history, time travel, backups) pull in opposite directions. Decide at design time which data stays immutable and which must remain erasable, and keep personal data out of the immutable parts where possible.
- Keep a **copy inventory**: every place personal data lives, including old table versions, backups, extracts and caches. A delete in the main table alone is not erasure.
- Three methods: **delete and rewrite** the files (costly rewrites, complete), **anonymize** (keeps analytical value, must be irreversible), **crypto-shredding** (encrypt per person, destroy the key; cheap erase, every read pays to decrypt).

## Budgeting

- Size for peak load plus roughly twelve months of growth, and look further ahead than it takes to procure more capacity.
- Know the pricing model (on-demand per query or compute-second vs committed capacity) before designing; the same workload can cost very differently.
- Treat the capacity plan as a budget, tag costs with the owning pipeline or team, and review it against that budget.
