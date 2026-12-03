---
name: parquet-layout
description: Designs and debugs Parquet data layouts by reasoning from the file's internals (row groups, column chunks, pages, footer metadata, encodings, compression, definition and repetition levels, min/max statistics, page indexes and Bloom filters). Covers choosing row group and file sizes, sort and partition columns for data skipping, codecs, schema changes between files, nested data, and the small-files problem. Use when choosing or tuning a file format for analytics, deciding row group size or compression codec, a Parquet scan reads more than expected or predicate pushdown does not skip, files are too small or too many, schema changes break readers, or the user asks how Parquet encodes, stores nulls, or why random lookups on Parquet are slow.
---

# Parquet layout: design files a reader can skip

Source: distilled from the Parquet course on [LDEFF](https://ldeff.io). Encodings, types and nested-data detail are in [references/internals.md](references/internals.md).

## Mental model

- **Hybrid layout:** a file splits rows into **row groups**; inside each, every column is stored contiguously as a **column chunk**; each chunk is a run of **pages** (the unit of encoding and compression).
- **Footer first:** a reader reads the footer (schema, row count, every chunk's offset, size and min/max statistics), then seeks only to the chunks it needs. The file starts and ends with the magic bytes `PAR1`, and the footer length sits just before the final `PAR1`.
- **Write once:** a writer buffers a whole row group in memory, writes the footer last, and never edits a finished file. Any change means a new file.
- **Skipping happens in levels:** folder partitions, then files, then row groups (min/max), then pages (page index), then values (Bloom filters for equality). Each level only helps if the data is laid out so its ranges are narrow.

## Workflow: design or fix a layout

1. **List the dominant query filters and joins.** Layout is for the 80% case; every extra organizing step makes writes slower.
2. **Partition (folders) by a column with few distinct values** that appears in most filters (typically a date). Each partition should still hold at least one full-size file. Too fine gives many small files and heavy metadata; too coarse forces reading whole partitions.
3. **Sort within files by the next most-filtered column(s).** Sorted data gives each row group a tight min/max range, so pushdown can skip it. A multi-column sort mostly helps the leading column.
4. **Size things:** files 128 MB to 1 GB, row groups 64 to 512 MB (writer default is usually 128 MB), pages about 1 MB. Larger row groups mean longer sequential reads and better compression but more writer memory.
5. **Pick a codec:** ZSTD for a good size/speed balance, Snappy or LZ4 when CPU is the bottleneck, none when storage is very fast and decode dominates.
6. **Verify skipping:** inspect the footer (`parquet-tools`, `pyarrow.parquet.ParquetFile(...).metadata`, DuckDB `parquet_metadata()`) and check that min/max ranges per row group are narrow for the filtered columns.

## Quick checks

| Symptom | Likely cause | Fix |
|---|---|---|
| Filter scans almost every row group | Data not sorted on the filter column, so every min/max range covers the value | Sort or cluster by that column on write |
| Equality filter on a high-cardinality ID still reads a lot | Min/max ranges are wide | Add a Bloom filter for that column, or sort by it |
| Thousands of KB-sized files | Many small writes or too many write tasks | Batch writes longer or compact later |
| Writer OOM | Row group buffered in memory is too large, or many open partition writers | Smaller row groups, fewer concurrent partitions per task |
| One huge file read by one task | Engine splits scans by row group and the file has one giant group | Smaller row groups |
| Column read back as null after a rename | Readers match by name | Use a table format with column IDs, or add the column under the old name |
| Point lookups are slow | Each value needs its whole page fetched and decoded, per column | Use a row store or index for lookups; Parquet is for scans |
| Very wide table slow to open | The footer is decoded from the start for every file | Fewer columns per table or fewer, larger files |

## Rules of thumb

- Parquet is for analytics scans. Land raw data in its arrival format, use a row-oriented binary format (such as Avro) for record streams, Parquet for analytics, and text only for export.
- Never compress a whole text file as one stream if workers must split it; Parquet stays splittable because each page is compressed on its own.
- Each file carries the schema it was written with, so readers reconcile schema changes across files. Adding or dropping optional columns is safe; renames and type changes need a table format or a rewrite.
- Store timestamps with explicit unit and UTC flag, and money as DECIMAL, not floating point.
- For managing files as tables (atomic commits, compaction, deletes), see the `open-table-formats` skill.
