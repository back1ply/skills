# Spark internals that drive tuning decisions

## Contents

- [Deployment modes](#deployment-modes)
- [Plans, actions and recomputation](#plans-actions-and-recomputation)
- [Scheduling](#scheduling)
- [Memory layout](#memory-layout)
- [Shuffle mechanics](#shuffle-mechanics)
- [Aggregation](#aggregation)
- [Structured Streaming](#structured-streaming)

## Deployment modes

- **Cluster mode:** the driver runs inside the cluster. **Client mode:** the driver runs where you submitted (laptop, notebook, edge node), so its network link to executors matters. **Local mode:** driver and executors in one JVM.
- Requests are not grants: the cluster manager places executors only where a single worker has the cores and memory for a whole executor.

## Plans, actions and recomputation

- A DataFrame or RDD holds no data; it describes partitions and how to compute them from parents.
- Execution starts only when an action (`count`, `write`, `collect`, `show`) asks for a result.
- Lost partitions are recomputed from lineage, not restored from replicas. Long lineages make recovery slow; checkpoint or write intermediate results for very long iterative jobs.
- Non-deterministic steps (random, current time, unordered `limit`) can produce different values when recomputed. Persist them if the value must stay fixed.

## Scheduling

- Driver: action, then job, then stages (cut at shuffles), then tasks (one per partition) placed on free cores.
- Task slots per executor = `spark.executor.cores` / `spark.task.cpus`.
- A stage with more tasks than total slots runs in waves; the last wave may leave cores idle. Partition counts that are a multiple of total slots use the cluster evenly.
- FIFO scheduling lets one large job hold the cluster; FAIR scheduling with pools shares it between concurrent jobs in one application.

## Memory layout

Executor JVM heap (`spark.executor.memory`):

| Region | Size | Holds |
|---|---|---|
| Reserved | 300 MB | Spark internals |
| User memory | (heap - 300 MB) x (1 - `spark.memory.fraction`) | Your objects, UDF data structures |
| Unified memory | (heap - 300 MB) x `spark.memory.fraction` (0.6) | Execution (shuffles, joins, sorts, aggregations) and storage (cache) |

- Within unified memory, `spark.memory.storageFraction` (0.5) protects that much cache from eviction; beyond it, execution can evict cached blocks, but cache cannot evict execution.
- Running tasks share execution memory dynamically; with N running tasks, each is guaranteed about 1/(2N) and can take up to 1/N.
- Spark SQL stores rows in a compact binary format (Tungsten), not as Java objects, which cuts memory and GC work.
- Off-heap memory (`spark.memory.offHeap.enabled`, `spark.memory.offHeap.size`) is outside the garbage collector's reach and must be counted in the container size.
- Container size on YARN/Kubernetes = heap + overhead (+ off-heap + PySpark memory when set).

## Shuffle mechanics

- Map side: each map task sorts its output by target partition and writes **one data file plus one index file** to local disk (sort-based shuffle).
- Map tasks report output locations to the driver; reduce tasks fetch their partition from every map task's file.
- Losing an executor loses its shuffle files, so the map tasks that wrote them rerun before the reducers retry. An external shuffle service or remote shuffle storage keeps files available after an executor dies, which dynamic allocation relies on.
- Shuffle cost = local disk writes + network transfer + reads + (de)serialization. Every avoided shuffle is a large win.

## Aggregation

- Spark aggregates in two phases: partial aggregation per partition before the shuffle, then a final merge after it. Only one row per key per map task crosses the network.
- `HashAggregate` is used when all aggregation buffers are fixed-width types; some aggregates over variable-width values (for example, `min`/`max` on strings in older versions) fall back to `SortAggregate`, which sorts first and is slower.
- `HashAggregate` that runs out of memory spills sorted runs and merges them; the plan still shows `HashAggregate`, so check spill metrics.
- `collect_list` / `collect_set` on a skewed key builds one huge buffer and is a classic OOM.

## Structured Streaming

- **Micro-batches:** each batch is planned and scheduled like a small batch job. Every batch pays fixed planning and scheduling overhead.
- **Triggers:** default (start the next batch as soon as the last ends), fixed interval (`processingTime`), or `availableNow` (process what exists at start, then stop, which suits scheduled incremental jobs).
- **Batch size:** a batch takes everything new unless capped (`maxOffsetsPerTrigger` for Kafka, `maxFilesPerTrigger` for files). Small batches waste time on overhead; large ones raise latency and memory.
- **Event time vs processing time:** event time is a column in the data; processing time is when Spark sees the row. Window by event time.
- **Watermark:** latest event time seen minus a delay threshold. Windows older than the watermark are finalized and their state dropped. A short delay gives fresh but less complete results; a long one keeps more state.
- **Output modes:** append (emit a window once, when final), update (emit changed rows each batch), complete (emit the full result each batch, so only for small results).
- **State store:** the default keeps state on the JVM heap (GC pressure with large state); RocksDB keeps it in native memory and local disk.
- **Checkpoint:** offsets are logged before a batch runs and a commit after it, so after a restart any batch without a commit is replayed. Never share or delete a checkpoint between query versions casually.
- **Exactly-once** needs a replayable source, the checkpoint, and an idempotent or transactional sink. `foreachBatch` is at-least-once unless the write uses the batch id to replace or skip already-written batches.
- Newer Spark versions and some platforms add lower-latency streaming modes with long-running tasks; check your version's documentation for supported sources, sinks and operators before relying on them.
