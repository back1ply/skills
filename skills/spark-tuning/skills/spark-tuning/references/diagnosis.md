# Diagnosing Spark jobs: symptom, cause, fix

## Contents

- [Spill](#spill)
- [Data skew](#data-skew)
- [Out of memory](#out-of-memory)
- [Shuffle partition count](#shuffle-partition-count)
- [Joins](#joins)
- [Output files](#output-files)
- [PySpark](#pyspark)
- [Resources and allocation](#resources-and-allocation)
- [Interpreting the physical plan](#interpreting-the-physical-plan)

## Spill

**Symptom:** stage metrics show spill; tasks slow but succeed.
**Cause:** a partition, once decompressed and decoded in memory (often several times its size on disk), exceeds the memory one task can get. Memory per task is roughly unified memory divided by the number of tasks running at once in the executor, which is its core count.
**Fixes, in order:**
1. More, smaller partitions: raise `spark.sql.shuffle.partitions` for shuffle stages, or lower `spark.sql.files.maxPartitionBytes` for read stages.
2. Fewer cores per executor with the same memory, so each running task gets a bigger share.
3. More executor memory, last.

## Data skew

**Symptom:** one or a few tasks run far longer than the median; the job may pass one day and fail the next on the same code.
**Cause:** a shuffle sends every row of one key to one partition. The scheduler fills slots without looking at partition size, so whether the heavy task survives depends on what else happens to run beside it in the same executor. A retry can pass by luck.
**Fixes:**
- Turn on AQE skew join handling (`spark.sql.adaptive.skewJoin.enabled`, default on with AQE). It splits partitions larger than both 5x the median and 256 MB by default.
- Salt the hot key: add a random suffix on the big side, replicate the matching rows on the small side, join, then drop the salt.
- Aggregate in two steps: pre-aggregate on (key, salt), then on key.
- Broadcast the small side if it fits, which removes the shuffle entirely.
- Filter out or handle nulls and placeholder keys separately; they are a common hidden hot key.

## Out of memory

Identify which process failed, then which tasks:

| Pattern | Cause | Fix |
|---|---|---|
| Every task in the stage fails | Partitions too big for the memory per task | More partitions, fewer cores per executor, then more memory |
| Only tasks with far more input fail | Skew | See [Data skew](#data-skew) |
| Task OOM with zero spill | Operation that cannot spill: shuffle hash join build side, a giant row or array, a large `collect_list` | Force sort-merge join, or split the giant values |
| Container killed by YARN/Kubernetes, heap looked fine | Off-heap or Python worker memory exceeded the overhead | Raise `spark.executor.memoryOverhead` (or `spark.executor.pyspark.memory`) |
| Driver OOM | Results pulled back: `collect()`, `toPandas()`, broadcast of a table larger than expected, huge task metadata from millions of files | Write results out instead; cap broadcast; compact small input files |

## Shuffle partition count

- Too many: many tiny tasks and many small network fetches. AQE coalescing (`spark.sql.adaptive.coalescePartitions.enabled`) merges adjacent small partitions toward `spark.sql.adaptive.advisoryPartitionSizeInBytes` (64 MB default).
- Too few: each reduce task gets a huge partition and spills. AQE never splits partitions (except for skew joins), so it cannot fix this.
- Practical rule: set `spark.sql.shuffle.partitions` so the largest shuffle gives roughly 100-200 MB per partition, and let AQE coalesce the rest.

## Joins

| Strategy | Shuffle? | When Spark uses it | Watch out for |
|---|---|---|---|
| Broadcast hash join | No (small side copied to every executor) | One side under the broadcast threshold, or hinted | Driver and executor memory if the "small" side is not small |
| Sort-merge join | Both sides | Default for large equi-joins | Sort cost; skew |
| Shuffle hash join | Both sides | Preferred via config or hint; one side much smaller per partition | Build side cannot spill, so OOM risk |
| Bucketed join | No | Both tables bucketed on the join key with compatible bucket counts | Bucketing must be set when writing |

- A hint is only honored when that strategy supports the join type (for example, a broadcast hint cannot broadcast the outer side of a full outer join).
- With AQE, a sort-merge join can switch to broadcast at run time when a side's real size after its shuffle falls under the threshold.

## Output files

- Each write task writes its own file(s), so file count follows the partition count at write time.
- `partitionBy(col)` makes each task write one file per value it holds: up to tasks x values files.
- To control file count: `repartition(n)` or `repartition(col)` before the write. Use `coalesce(n)` only when the upstream stage is cheap, because it also reduces that stage's parallelism.
- Table formats offer optimized writes and compaction; prefer those on lakehouse tables.

## PySpark

- DataFrame methods and built-in functions run in the JVM; Python only sends commands. They are as fast as Scala.
- A plain Python UDF runs in separate Python worker processes: rows are serialized out and back. Replace with built-in functions where possible.
- If you need Python, use a Pandas UDF (Arrow, columnar batches, one call per batch instead of per row).
- Python workers live outside the JVM heap; give them memory through overhead or `spark.executor.pyspark.memory`.
- Spark Connect moves the driver to a long-running server; clients send unresolved plans over gRPC and share that server's executors, so one heavy client can slow the others.

## Resources and allocation

- Static allocation holds executors for the whole run. Dynamic allocation releases idle executors and requests more when tasks queue, doubling the request each round.
- Without an external shuffle service, shuffle tracking holds on to any executor still storing shuffle output until those files are no longer needed, so they do not shrink as fast as expected.
- An executor larger than any single worker's free cores or memory is never granted; the application waits forever with no executors.

## Interpreting the physical plan

- Use the SQL tab's final plan after the run. Read bottom-up: scans at the bottom, output at the top.
- `Exchange` = shuffle. `BroadcastExchange` = broadcast of one side.
- Sort-merge join appears as a `Sort` over an `Exchange` on both inputs; broadcast hash join shows `BroadcastExchange` on the small side only.
- `AQEShuffleRead coalesced` or `skewed` shows what AQE did to that shuffle.
- Operators with the same `*(n)` codegen id are fused into one generated function.
- Check that filters appear as `PushedFilters` in the scan; if not, the source is read in full.
