# Formats and maintenance

## Contents

- [Format comparison](#format-comparison)
- [Concurrency](#concurrency)
- [Pruning and evolution](#pruning-and-evolution)
- [Snapshots, time travel and incremental reads](#snapshots-time-travel-and-incremental-reads)
- [Streaming into a table](#streaming-into-a-table)
- [Maintenance jobs](#maintenance-jobs)
- [Catalogs](#catalogs)

## Format comparison

| | Apache Iceberg | Delta Lake | Apache Hudi | DuckLake |
|---|---|---|---|---|
| Metadata shape | Tree of files: metadata JSON, manifest list, manifests | Ordered log of numbered JSON commit files plus Parquet checkpoints (`_delta_log`) | Timeline of actions in `.hoodie` | Tables in a SQL database (snapshots, file lists, schemas, statistics) |
| Commit step | Catalog atomically swaps the pointer to a new metadata file | Write the next numbered log file only if it does not exist yet | Complete an action on the timeline | One database transaction |
| Finding rows to change | Prune files by statistics, then scan | Prune files by statistics, then scan | Look up record keys in an index | Statistics in the database |
| Merge-on-read | Position and equality delete files; deletion vectors in newer spec versions | Deletion vectors | Log files merged with base files | Delete files |
| Partition evolution | Yes, with hidden partition transforms | Via liquid clustering instead of evolving partitions | Limited | Yes |
| Strengths | Engine-neutral, schema and partition evolution, column IDs | Tight Spark and Databricks integration, simple log | Upsert-heavy and CDC ingestion with record-level indexes | Fast planning, small writes stored as rows (inlining), simple SQL catalog |

Choose by the engines that must share the table, upsert and streaming needs, evolution needs, and what your platform supports well. Interoperability layers can expose one table in several formats, but treat one format as the writer of record.

**Metadata as files vs in a database:** files need only storage access and scale with the object store; a database plans queries faster and commits in one transaction but is one more service that every read and write depends on.

## Concurrency

- **Pessimistic (locking):** writers wait for a lock. Simple, but a stuck writer blocks others.
- **Optimistic (common in table formats):** each writer works from its own snapshot, then commits conditionally. If another commit landed first, the format checks whether it touched what this writer read or rewrote:
  - No overlap: rebase and commit.
  - Overlap: abort; the job retries from the new snapshot.
- Appends almost never conflict. Updates, deletes, merges and compaction on the same files do, so retries grow with commit frequency. Isolation settings (serializable vs snapshot isolation in some formats) trade conflict strictness for throughput.

## Pruning and evolution

- Per-file column statistics stored with the table metadata let a reader prune partitions, then files, then (inside Parquet) row groups, without opening every file footer.
- Hidden partitioning (Iceberg) records how a partition value derives from a column (`day(event_ts)`, `bucket(16, id)`), so users filter on the column itself and still get pruning.
- Partition evolution: after a partition change, only newly written files use the new spec; existing files stay as they are, and queries prune both. No rewrite required.
- Column IDs: the table, not the files, holds the schema and gives every column an ID, so renames and reorders rewrite no data and all engines agree. Name-matched formats see a rename as drop plus add.

## Snapshots, time travel and incremental reads

- Query an earlier snapshot by ID or timestamp while its files still exist.
- **Write-audit-publish:** stage a change invisibly (a branch, an uncommitted snapshot, or a staging table), audit it, then make it current in one commit.
- **Incremental consumption:** store the last commit processed as a checkpoint and read only later commits (change data feed, incremental scan). Commit ordering protects against skipping a write still in flight.
- Time travel cost: every reachable snapshot pins all its files, including files later rewritten or deleted. Retention window = storage bill.

## Streaming into a table

Very frequent commits hurt a table in three ways:

1. A metadata write per commit, so metadata grows fast.
2. Small data files, so reads slow down.
3. More concurrent commits, so more conflicts with compaction and updates.

Mitigations: longer trigger intervals where freshness allows, compaction trailing ingestion (compacting eagerly burns compute; compacting lazily leaves the newest data slow to read), metadata compaction, and (in DuckLake) inlining small inserts as rows until flushed to Parquet.

## Maintenance jobs

| Job | What it does | Notes |
|---|---|---|
| Compaction / optimize | Rewrites small files and applies pending deletes into large files | Can be sorted or clustered; conflicts with concurrent updates |
| Expire snapshots / vacuum | Drops old snapshots and deletes files only they referenced | Sets the time-travel horizon |
| Remove orphan files | Deletes files in the table location that no snapshot names | Use an age threshold (days) so in-progress writes are never deleted |
| Metadata compaction | Rewrites manifests or writes log checkpoints | Keeps query planning to a few reads |

## Catalogs

- The catalog holds the pointer to each table's current metadata and performs (or guards) the compare-and-swap that commits a change.
- Some catalogs (for example REST catalogs such as Polaris or Unity Catalog) also check engine permissions and vend short-lived storage credentials, removing the need to hand engines permanent storage keys.
- Catalog availability matters: if it is down, no engine can commit, and often none can plan.
