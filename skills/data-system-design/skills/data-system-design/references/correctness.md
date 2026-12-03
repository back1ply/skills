# Correctness patterns

## Contents

- [Atomic writes](#atomic-writes)
- [Idempotency](#idempotency)
- [Delivery guarantees](#delivery-guarantees)
- [Write-audit-publish](#write-audit-publish)
- [Change capture](#change-capture)
- [Streaming trade-offs](#streaming-trade-offs)
- [Backfills and rollbacks](#backfills-and-rollbacks)
- [Stragglers and closing periods](#stragglers-and-closing-periods)
- [Sizing](#sizing)

## Atomic writes

- A write must be all or nothing. If a write spans multiple statements with no surrounding transaction, or multiple objects in object storage, a failure midway exposes half-written results to readers.
- Ways to get atomicity: one database transaction; write to a staging location then swap (rename a table, repoint a view); a table format commit (one conditional metadata step).

## Idempotency

- A step is idempotent when running it again with the same input leaves the same result. Retries, reruns while debugging, and backfills all depend on it.
- Idempotent writes: overwrite the partition you computed (delete-then-insert the day), `MERGE` on a key, or write deterministic file names that replace themselves.
- Not idempotent: blind append, auto-increment keys assigned at load time, "now()" stamped into outputs, side effects (emails, API calls) without a dedup key.
- **End to end:** a single step that appends blindly makes every rerun of the pipeline risky.

## Delivery guarantees

| Guarantee | How it arises | Risk |
|---|---|---|
| At-most-once | Save progress (offset) **before** writing output | Crash between the two loses records |
| At-least-once | Save progress **after** writing output | Crash between the two repeats records |
| Exactly-once (effectively) | Replayable source + checkpointed progress + idempotent or transactional sink | Every part must cooperate |

- Missing records are harder to notice than duplicates: they only show up when you compare counts with the source. Reconcile counts.
- Usual practice: at-least-once plus an idempotent sink (dedupe on a key, merge, or replace by batch ID).
- Choose at-most-once when a duplicate costs more than a gap, for example a non-repeatable action such as charging a card or sending a notification.

## Write-audit-publish

- The dangerous failures are quiet: every job is green and every write is atomic, but the output is wrong because an assumption stopped holding (a source changed meaning, a join fanned out).
- WAP: stage the output somewhere hidden from consumers (staging table, branch, unpublished snapshot), run audits, then publish atomically. On failure, consumers keep yesterday's good data.
- The staging copy and audit queries cost a little; rebuilding stakeholder confidence after a bad number costs far more.

## Change capture

| Method | Catches | Misses / costs |
|---|---|---|
| Timestamp filter (`updated_at > last_run`) | Inserts and updates that bump the timestamp | Edits that keep the old timestamp, hard deletes, clock skew |
| Overlap window (re-read the last N days) | Late or slow-to-commit changes inside the window | Extra reads; needs deduplication; still misses deletes |
| Log-based CDC (database transaction log) | Every insert, update and delete, with little source load | More moving parts: connector, log retention, ordering, schema changes |
| Full snapshot compare | Everything, including deletes | Reads the whole source each run |

A physically deleted row is simply gone from the source; detect them with CDC, soft-delete flags, or a key comparison.

## Streaming trade-offs

- A watermark is a bet that nothing older than it is still on the way. An eager watermark gives fresh but possibly incomplete results; a patient one is accurate but late.
- Streams run continuously: recovery means restoring state from a checkpoint, and an on-call rotation that covers nights and weekends.
- Frequent commits each carry a cost: more metadata and many small files, which keep reads slow until compaction catches up.

## Backfills and rollbacks

- Organize processing by partition (typically by day); then a bug fix means recomputing just the partitions it touched.
- A **rollback** restores a table's earlier version (time travel, backup). A **backfill** reprocesses history with corrected logic; it only works if raw inputs were retained and every step is idempotent.
- Isolate backfills: cap its concurrency and resources so it does not starve daily runs or hammer sources, land its output in a separate table, validate, then swap it in.

## Stragglers and closing periods

- Measure how late data really arrives, then set a lateness bound and the point at which a period is **final**. Without them every number is silently provisional.
- A lookback window recomputes the last N periods each run; widening it captures more stragglers at a higher cost per run.
- After a period is final, choose one correction policy and tell consumers: **restate** the closed period, or **book the correction** in the current period.

## Sizing

- Batch: required throughput = data volume / processing window. Halving the window doubles the rate needed.
- Stream: size for per-record latency and throughput together; batching raises throughput but makes records wait.
- Try one machine first (DuckDB, Polars, one big VM) and move to a distributed engine only when the work no longer fits.
- A skewed key lands on one worker however big the cluster is; split the key instead of adding memory.
- Storage = daily volume x retention x copies (replicas, backups, environments, versions); a lifecycle policy (cheaper tiers, then deletion) caps it.
