---
name: spark-tuning
description: Diagnoses and fixes slow or failing Apache Spark jobs by reasoning from how Spark executes them (driver and executors, lazy plans, stages split at shuffles, a task for each partition, unified memory, AQE). Covers spill, data skew, executor and driver OOM, shuffle partition counts, join strategy, small output files, PySpark UDF cost, dynamic allocation and Structured Streaming triggers, watermarks and checkpoints. Use when a Spark job is slow, runs out of memory, spills, has one straggler task, writes too many files, or the user asks how to read the Spark UI or a physical plan, tune spark.sql.shuffle.partitions or executor memory, choose broadcast vs sort-merge join, or size a streaming micro-batch.
---

# Spark tuning: reason from the execution model

Source: distilled from the Spark course on [LDEFF](https://ldeff.io). Symptom-by-symptom fixes are in [references/diagnosis.md](references/diagnosis.md); memory layout, joins, aggregation and streaming internals are in [references/internals.md](references/internals.md).

## Mental model in six lines

1. An application is one **driver** process plus **executor** processes that a cluster manager places on workers. An executor must fit inside a single worker, or it is never granted.
2. Transformations only build a plan; an **action** triggers a **job**. Catalyst optimizes the plan from size estimates before anything runs.
3. A job splits into **stages** at every shuffle (wide dependency). Narrow steps inside a stage are pipelined with no data movement.
4. A stage runs **one task for each partition**. Tasks beyond the free cores run in waves.
5. All tasks in an executor share one **unified memory** pool. A task that outgrows its share **spills** to local disk; an operation that cannot spill throws **OOM**.
6. With **AQE** on, Spark re-plans after each shuffle from real sizes, so the plan that actually ran can differ from `explain()`.

## Workflow: fix a slow or failing job

1. **Find the expensive stage.** In the Spark UI Jobs/Stages tabs, sort by duration. Note whether it reads input, shuffle read, or shuffle write.
2. **Read its summary metrics.** Compare the median to the max for duration, input and shuffle read:
   - Max far above median: **skew** (one hot key).
   - All tasks slow and spilling: **partitions too big** for the memory per task.
   - Thousands of tiny tasks, each a few ms: **too many partitions** (scheduling overhead).
3. **Open the SQL tab and read the final plan bottom-up.** Check which join strategy ran, where `Exchange` (shuffle) nodes sit, and what `AQEShuffleRead` says (coalesced, skewed).
4. **Apply the matching fix** from [references/diagnosis.md](references/diagnosis.md). Change one thing at a time.
5. **Re-run on the same input** and compare stage time, spill and shuffle bytes, not just wall-clock time.

## Quick checks

| Look for | Likely meaning |
|---|---|
| `Spill (Memory)` and `Spill (Disk)` both non-zero | One spill, reported at two sizes; partitions too big for memory per task |
| One task 10x the median | Skewed key; more memory will not fix it |
| OOM with no spill | An operation that cannot spill (hash join build side, huge row, collect) |
| Driver OOM | `collect()`, `toPandas()`, or a table collected for broadcast |
| `SortMergeJoin` with one tiny side | Broadcast missed: stale or missing statistics, or threshold too low |
| Output has thousands of small files | Too many partitions at write time, or `partitionBy` on a high-cardinality column |
| Executors tab shows GC time in red | Over 10% of task time in GC: too many objects on heap, or cores per executor too high for its memory |
| Python UDF in the plan (`BatchEvalPython`) | Row-by-row serialization to Python workers; prefer built-ins or a Pandas UDF |

## Defaults worth knowing (check your version)

- `spark.sql.files.maxPartitionBytes` = 128 MB caps each file-read partition.
- `spark.sql.shuffle.partitions` = 200, whatever the data size. AQE coalescing can merge small ones but never splits big ones, so set it high enough for your largest shuffle.
- `spark.sql.autoBroadcastJoinThreshold` = 10 MB.
- Unified memory = `spark.memory.fraction` (0.6) of (heap minus 300 MB reserved). Execution can evict cached blocks; cache can never evict execution.
- On YARN or Kubernetes, the container also holds `spark.executor.memoryOverhead` (default max(384 MB, 10% of executor memory)) for off-heap, native and Python worker memory.

## Rules of thumb

- Fix skew by splitting the hot key (AQE skew join, or salting), not by adding memory.
- Prefer `repartition` to reduce file count when the upstream work is heavy; `coalesce` shrinks the whole stage's parallelism, not just the write.
- Keep statistics fresh (`ANALYZE TABLE`) so the optimizer can choose broadcast joins.
- Read the final plan after the run, never only the pre-run `explain()` output.
- Start small: a job that fits on one machine may not need a cluster.
