# Parquet internals

## Contents

- [Why row groups and column chunks](#why-row-groups-and-column-chunks)
- [Type system](#type-system)
- [Encodings](#encodings)
- [Compression](#compression)
- [Nulls and nested data](#nulls-and-nested-data)
- [Read path](#read-path)
- [Write path](#write-path)
- [Known limits](#known-limits)

## Why row groups and column chunks

- Row layouts keep a record's values together: cheap to write and fetch whole records (OLTP), wasteful when a query needs 3 columns of 50.
- Pure column layouts keep each column apart: queries read only the columns they need, and similar values compress well, but writing or rebuilding one record touches every column's location.
- Parquet's hybrid: row groups bound how far apart a record's values can be, while column chunks keep scans columnar. Most formats called "columnar" (Parquet, ORC) are hybrid.
- Any file format settles four things: text or binary, schema embedded or not, row- or column-oriented, splittable or not. Parquet: binary, embedded schema, hybrid columnar, splittable by row group.

## Type system

- Physical types (8 in total): BOOLEAN, INT32, INT64, INT96 (legacy timestamps), FLOAT, DOUBLE, BYTE_ARRAY, FIXED_LEN_BYTE_ARRAY. Keeping the set small keeps readers simple.
- Logical types are annotations on physical types: STRING on BYTE_ARRAY, DATE on INT32, DECIMAL on INT32/INT64/FIXED_LEN_BYTE_ARRAY/BYTE_ARRAY, TIMESTAMP on INT64.
- TIMESTAMP stores a count since the Unix epoch with a unit (millis, micros, nanos) and an `isAdjustedToUTC` flag. Mismatched units or flags between writer and reader are a common source of shifted times.
- DECIMAL stores an unscaled integer; precision and scale live in the schema.
- Binary storage keeps numbers in machine form; text formats store digits that must be parsed, which costs CPU and loses type information.

## Encodings

| Encoding | How it works | Fits |
|---|---|---|
| PLAIN | Values back to back | High-cardinality data with no pattern |
| Dictionary (RLE_DICTIONARY) | Distinct values stored once in a dictionary page; data pages hold small integer indexes | Low-cardinality columns (status, country, category) |
| RLE / bit-packing hybrid | Runs of equal values as (value, count); other integers packed into the bits their max needs | Dictionary indexes, booleans, definition/repetition levels |
| DELTA_BINARY_PACKED | First value, then bit-packed differences | Sorted or slowly increasing integers (IDs, timestamps) |
| DELTA_LENGTH_BYTE_ARRAY | All string lengths delta-encoded together, then the bytes | Many short strings |
| DELTA_BYTE_ARRAY | Shared prefix length with the previous value plus the suffix | Sorted strings (URLs, paths, keys) |
| BYTE_STREAM_SPLIT | Regroups byte i of every value together (no size change by itself) | Floats and doubles, to help the codec |

- Dictionary fallback: when a chunk's dictionary exceeds the writer's limit (commonly 1 MB), the rest of the chunk switches to a fallback encoding. High-cardinality columns often end up PLAIN or delta-encoded.
- Sorting before writing improves almost every encoding (longer runs, smaller deltas, longer shared prefixes).

## Compression

- Encoding first (uses knowledge of the column), then a general-purpose codec on each page's bytes.
- Each page is compressed independently, so readers can decompress only the pages they need.
- Choosing a codec: smaller files vs decompression CPU. Typical order from smallest to fastest: ZSTD or GZIP, then Snappy or LZ4, then uncompressed.
- Data in memory is usually several times larger than on disk once decompressed and decoded; size compute for the in-memory size.

## Nulls and nested data

- **Record shredding:** every leaf field of a nested schema becomes its own column, so reading `address.city` loads only that leaf.
- **Definition level:** the count of optional or repeated ancestors along the value's path that are defined. In a flat optional column it is 0 (null) or 1 (present), so nulls cost no stored value.
- **Repetition level:** at which repeated field on the path a value repeats; 0 means a new record starts.
- Together the two levels let a reader rebuild any nesting of lists, structs and nulls from flat columns.

## Read path

1. Read the last 8 bytes (footer length plus `PAR1`), then the footer.
2. Prune row groups whose min/max statistics prove no row can match (predicate pushdown).
3. With a page index (column index plus offset index), prune pages inside the remaining row groups.
4. For equality filters, consult Bloom filters, which answer "definitely not here" or "maybe".
5. Seek to and read just the column chunks or pages the query uses; decompress, decode, then apply the filter row by row.

- Min/max can only rule data out. If the value falls inside a row group's range, that group gets read, whether or not any row actually matches.
- Statistics are only as good as the layout: unsorted data gives every row group the full range.

## Write path

- The schema is fixed by the time the first row group is written; a record that introduces a field must go into a new file.
- A whole row group is held in writer memory because each column chunk is written contiguously.
- Offsets and statistics are known only after data is written, so the footer is appended at the end and the file is produced in a single pass.
- Finished files are immutable in practice; changing one value can change page sizes and shift every later offset.
- Row group size caps rows: with very wide values (large JSON blobs, embeddings), a size-limited row group holds few rows, so writers must choose between memory pressure and short reads.

## Known limits

- Random access costs a whole page decode per column touched.
- The footer is a single serialized structure, so very wide schemas pay to decode it on every file open.
- New encodings take years to reach all readers, so writers often stick to the widely supported set.
- Despite this, Parquet remains the default analytics format because nearly every engine reads and writes it.
