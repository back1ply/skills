---
name: open-table-formats
description: Explains, chooses and operates open table formats (Apache Iceberg, Delta Lake, Apache Hudi, DuckLake) by reasoning from how they turn immutable files in object storage into tables (metadata layer, snapshots, atomic conditional commits, optimistic concurrency, copy-on-write vs merge-on-read, deletion files, statistics-based pruning, partition and schema evolution). Covers time travel, write-audit-publish, incremental reads, compaction, snapshot expiry, orphan cleanup, catalogs and streaming into tables. Use when choosing between Iceberg, Delta and Hudi, designing updates or deletes on a lakehouse table, commits conflict, queries slow down from small files or metadata growth, storage keeps growing, or the user asks how lakehouse ACID, time travel or catalogs work.
---

# Open table formats: files plus a metadata layer

Source: distilled from the Open Table Format course on [LDEFF](https://ldeff.io). Format-by-format differences and table maintenance are in [references/formats-and-maintenance.md](references/formats-and-maintenance.md).

## Mental model

- **Object storage has no notion of a table.** Nothing in plain storage identifies which objects belong to a dataset, and a multi-file write can half-succeed.
- **Folder-defined tables** ("every file under this path") must list the folder on every query (slow, paged object-store listings) and can only replace whole partitions.
- **A table format adds metadata that lists every data file.** Parquet describes the inside of one file; a table format describes which files make up the table.
- **Writers publish metadata after the data files; readers start from metadata.** A file that no metadata names is not part of the table.
- **Every commit makes a snapshot:** the complete list of files at that moment. Each new snapshot writes metadata only for the parts that changed and points at the existing metadata for everything else.
- **Committing is a single compare-and-swap:** it is accepted only when no one else has committed since the writer's starting version. Either everything appears, or nothing does.
- **One entry point** (a catalog pointer, or the log's latest entry) gives every engine the same current table.

## Workflow: design a lakehouse table

1. **Choose who runs it:** the warehouse (managed tables), a vendor running an open format, or your own team. Openness and control cost operational work. Prove the choice with a small MVP on your heaviest use cases, measured against requirements, not reputation.
2. **Pick the format by workload:** the engines that must read and write it, streaming upserts vs batch, need for partition evolution, and catalog support. See the comparison in the reference.
3. **Choose the update strategy** (below) per table, based on how often rows change compared with how often the table is read.
4. **Lay out the data:** partition on a low-cardinality filter column (with Iceberg, use hidden partition transforms such as `day(ts)`), sort or cluster on high-cardinality filter columns, and target 128 MB to 1 GB data files.
5. **Schedule maintenance from day one:** compaction, snapshot expiry, orphan cleanup and (for file-based metadata) metadata compaction.

## Copy-on-write vs merge-on-read

| | Copy-on-write | Merge-on-read |
|---|---|---|
| A change | Rewrites every data file that holds a changed row | Writes the change aside (delete files, deletion vectors, log files) |
| Writes | Slow and heavy for small changes | Fast |
| Reads | Simple and fast | Must merge changes at read time; slower until compacted |
| Fits | Read-heavy tables changed rarely, in batches | Frequent small updates and deletes, CDC, streaming upserts, followed by regular compaction |

Deletes can be marked **by position** (file plus row number: cheap to read, but the writer must first find the rows) or **by value** (an equality predicate: cheap to write, every read must check it).

## Quick checks

| Symptom | Likely cause | Fix |
|---|---|---|
| Commits fail with conflicts | Concurrent updates, deletes or compaction touching the same files | Retry with backoff; partition work so writers touch different files; schedule compaction away from updates |
| Reads get slower over the day | Small files and pending delete files from frequent commits | Compaction (rewrite data files), more often for hot partitions |
| Query planning slow | Too many snapshots or manifest files | Expire snapshots; rewrite or compact manifests or checkpoint the log |
| Storage keeps growing after deletes | Old snapshots still reference rewritten files | Expire snapshots past the time-travel window, then remove orphans |
| Files present in storage but not in the table | Orphans from failed writes | Orphan cleanup with a safety delay (days), never on very recent files |
| Rename broke old data | Format matches columns by name | Use a format with column IDs (Iceberg, Delta column mapping) |

## Rules of thumb

- Each query is pinned to a single snapshot for its whole run (snapshot isolation).
- Appends rarely conflict; updates, deletes, merges and compaction can conflict with each other.
- Time travel keeps every file a reachable snapshot names, so retention length is a storage decision.
- Write-audit-publish: write to a branch or unpublished snapshot, validate, then publish with one commit.
- Incremental readers keep the last snapshot or commit they processed and read only later ones.
- For the Parquet files underneath (row groups, encodings, statistics), see the `parquet-layout` skill.
