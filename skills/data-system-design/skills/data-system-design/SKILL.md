---
name: data-system-design
description: Designs and reviews data platforms by working backward from the consumers' requirements (freshness, grain, correctness, cost) and choosing components by trade-off, then making the result correct and operable (source ownership and change capture, raw history and replay, batch vs stream by freshness, throughput-based sizing, all-or-nothing and rerunnable writes, delivery guarantees, write-audit-publish, data checks with severities, scheduling, retries, backfills, late data, observability, CI/CD, access and erasure). Use when planning a new data pipeline or platform, reviewing an architecture, deciding whether streaming is worth it, making a pipeline safe to rerun or backfill, choosing incremental vs full rebuild, or a job succeeds but the data is wrong. For ingestion tool choice and transformation recipes, use etl-pipeline-design instead.
---

# Data system design: requirements first, correctness always

Source: distilled from the System Design course on [LDEFF](https://ldeff.io). Correctness patterns (all-or-nothing and rerunnable writes, delivery guarantees, backfills, late data) are in [references/correctness.md](references/correctness.md); operating the system (checks, scheduling, retries, observability, deployment, access, erasure) is in [references/operations.md](references/operations.md).

## What makes data design different

- It is judged by what lands at the sink, not by whether jobs succeed. **Green jobs can still ship wrong numbers**, since inputs and business expectations shift independently of your code.
- **Outputs are durable state.** Rolling back code does not undo a wrong number someone already read. Keep enough history (raw data, table versions) to rebuild outputs.
- Requirements trade against each other: fresher costs more, more consumers compete for resources, more guarantees add parts. **Pick the two or three requirements that matter most for each output**, choose the design that is strongest on those, and add only the parts they require.
- Spend care on **hard-to-reverse decisions** (publishing a metric, not keeping raw data, choosing who runs the tables). When unsure, take the reversible option.

## Workflow: design a pipeline from the sink backward

1. **Consumers and serving form.** Who reads the output, how (dashboard, table, API, file, model feature), at what level of detail, how fast, and how often refreshed. One shared table rarely serves everyone well. Each serving form drags in its own infrastructure: tables need physical layout work, APIs need an always-on service.
2. **Staleness budget and level of detail.** How stale may it be? That sets how often you read sources and whether you need streaming. Keep detail as fine as you can afford: it can always be aggregated up.
3. **Sources.** Find each source's owner and change process, whether it pushes or you pull, its rate limits, its retention, and how you will detect changes (timestamp filter, overlap window, or log-based CDC). Never overload a production source you do not run.
4. **Land raw, unchanged.** Keep raw history past the source's retention so fixed logic can rebuild the past. When the source's history is shorter than the business needs, only the source owner (or a changed requirement) can fix it.
5. **Storage and processing.** Cheap durable storage (object storage) for the truth, caches near compute for speed; a columnar format inside. Batch unless freshness demands streaming. Size batch by throughput (volume / window); size streams by latency and throughput together. Try a single node before a cluster.
6. **Correctness.** Atomic writes, idempotent steps end to end, an explicit delivery guarantee, write-audit-publish for outputs people trust, and data checks where failures enter.
7. **Operations.** Scheduling (on time or on data arrival), retries with backoff, backfill path, observability on the data (not just the jobs), environments and CI/CD, least-privilege access, an erasure plan.
8. **Budget.** Stored data = daily volume x retention x copies. Plan for the peak plus a year of growth, know the pricing model before designing, and tag spend by owner.

## Quick decisions

| Question | Default answer |
|---|---|
| Batch or streaming? | Batch, unless the freshness requirement is minutes or less and someone will act on it that fast |
| Lambda (batch + stream paths) or Kappa (one replayable stream)? | Lambda means two code bases; Kappa needs real streaming operations experience. Prefer one path |
| Recompute everything or only what changed? | Recompute everything first; switch to incremental only once the full run outgrows its window or budget |
| How should incremental runs write? | Append only if records are never corrected; otherwise replace the recomputed partitions, or upsert by key |
| Exactly-once? | Usually accept at-least-once delivery and make the sink idempotent |
| Timestamp filter for changes? | Misses edits that keep the old timestamp and hard deletes; use an overlap window or CDC |
| Run heavy and light queries together? | Separate resource pools; a cache or replica is faster but may be stale |
| Partition by what? | A column with few distinct values that most queries filter on; cluster by columns with many values; compact small files |
| Schema change in the source? | Select only needed columns and validate the schema at ingestion; at the sink, only add columns or publish a new versioned table |
| Build the table platform ourselves? | Decide who runs the tables and prove it with an MVP on the heaviest use cases |

## Related skills

- `etl-pipeline-design`: ingestion tools, transformation and orchestration patterns.
- `dimensional-modeling`: shaping the serving tables (grain, facts, dimensions, SCDs).
- `open-table-formats` and `parquet-layout`: table and file layer details.
- `spark-tuning`: when the processing engine is the bottleneck.
