# History and loading

## Contents

- [Normalization refresher](#normalization-refresher)
- [Surrogate keys](#surrogate-keys)
- [Loading a type 2 dimension](#loading-a-type-2-dimension)
- [Snapshot dimensions vs type 2](#snapshot-dimensions-vs-type-2)
- [Fact loads](#fact-loads)
- [Calendar, time zones and missing values](#calendar-time-zones-and-missing-values)

## Normalization refresher

Normalization controls redundancy so each fact is stored once and updates cannot leave contradictions.

- **1NF:** one atomic value per column (no lists or nested objects in a cell) and a primary key.
- **2NF:** no non-key column depends on only part of a composite key. Otherwise it repeats and causes update, insert and delete anomalies.
- **3NF:** no non-key column depends on another non-key column (no transitive dependency); move it to its own table.

Analytics denormalizes on purpose: data stored in the shape of the question means fewer joins. The price is copies that no schema constraint protects, so the pipeline must keep them consistent.

## Surrogate keys

- The warehouse owns the dimension key, so source key changes, reuse across systems, or clashes cannot break facts.
- A surrogate key must be **stable**: the same version of the same entity gets the same key on every rebuild. Sequence numbers assigned in load order change when you rebuild; a hash of the natural key plus the version start date does not.
- Never derive the key from attributes that change.
- Keep the natural (source) key as a regular column for lookups.
- Reserve keys for special rows (for example -1 Unknown, -2 Not applicable).

## Loading a type 2 dimension

Each load builds on the previous load's state, so loads must run in order. A bad run spreads into every later version.

1. Stage the incoming rows with a hash of the tracked (type 2) columns.
2. Match each incoming row by natural key against its **open** version:
   - New natural key: insert a version opening at the effective date.
   - Hash changed: close the current version (set `valid_to`) and insert a new open version.
   - Hash unchanged: do nothing.
   - Type 1 columns changed: update them in place on all versions (or only the current one, by design).
3. Keep validity ranges end to end: each version's `valid_to` equals the next version's `valid_from` (half-open ranges `[from, to)` avoid off-by-one gaps), and exactly one open version per natural key, with a far-future `valid_to` or null plus an `is_current` flag.

**Fact lookup:** a fact finds its dimension row by natural key **and** the version whose range contains the event's date, not the current version:

```sql
JOIN dim_customer d
  ON d.customer_nk = s.customer_nk
 AND s.event_ts >= d.valid_from
 AND s.event_ts <  d.valid_to
```

## Snapshot dimensions vs type 2

| | Type 2 | Snapshot (full copy per run) |
|---|---|---|
| Storage | Only changes | A full copy every run |
| Load | Depends on the previous state; must run in order | Each run stands alone; easy to rerun or backfill |
| Precision | Exact change times (if the source provides them) | Only the state at each run; changes between runs are lost |
| Fact join | Natural key + range contains event date | Natural key + snapshot date = fact date |

Snapshots suit dimensions that are cheap to copy and questions asked per day; type 2 suits large dimensions and exact history.

## Fact loads

- **Idempotent:** repeating a load with identical input must produce an identical table. Replace a whole partition (delete-then-insert the day, or overwrite the partition), or `MERGE` on the grain key. Never blind-append.
- **Deletes:** an incremental "changed since" extract never sees a deleted source row. Detect deletes separately (full key comparison, CDC delete events, soft-delete flags) and carry them into the fact.
- **Key lookup on every load:** replace natural keys with surrogate keys during the load; a lookup that finds nothing maps to the Unknown row, never drops the fact.
- **Late-arriving dimensions:** if a fact arrives before its dimension member exists, insert a placeholder (inferred) dimension row with the natural key and default attributes, then overwrite its attributes when the real row arrives.
- **Guard each load:** check row counts and totals against the source before publishing (see the integrity tests).

## Calendar, time zones and missing values

- A **date dimension** (one row per day) holds calendar and fiscal attributes, holidays and week numbers, so no query recomputes them. Time of day, if needed, gets its own small dimension rather than a row per second in the date table.
- Store the exact instant (UTC timestamp) on the fact. Name every date column for the day it means (`order_date_utc`, `order_date_local`), because an event near midnight can fall on different calendar days in UTC and in local time.
- Assign each fact to the date its event occurred. Using the load date instead shifts late-arriving rows onto the wrong day.
- Dimension attributes are never null in a star: use explicit "Unknown" (there should be a value but it is missing) and "Not applicable" (there cannot be one), because users filter and group on them.
- Measures may be null when truly unknown, since aggregates ignore nulls, but never replace a missing measure with 0 unless 0 is the real value.
