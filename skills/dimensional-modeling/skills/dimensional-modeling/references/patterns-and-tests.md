# Patterns and integrity tests

## Contents

- [Conformed dimensions and drill-across](#conformed-dimensions-and-drill-across)
- [Bridge tables](#bridge-tables)
- [One Big Table and nested data](#one-big-table-and-nested-data)
- [Integrity tests](#integrity-tests)

## Conformed dimensions and drill-across

- A conformed dimension has identical keys, column names and contents wherever it is used, which lets measures from separate processes be compared row for row.
- If two teams use one word for two things (two definitions of "category"), keep both as differently named attributes instead of forcing one.
- **Bus matrix:** business processes as rows, dimensions as columns, a mark where a process uses a dimension. Shared columns must conform; the matrix also orders which star to build next.
- **Drill-across** instead of joining facts directly:

```sql
WITH s AS (
  SELECT d.month, p.category, SUM(f.amount) AS sales
  FROM fact_sales f JOIN dim_date d USING (date_key) JOIN dim_product p USING (product_key)
  GROUP BY 1, 2
), r AS (
  SELECT d.month, p.category, SUM(f.amount) AS returns
  FROM fact_returns f JOIN dim_date d USING (date_key) JOIN dim_product p USING (product_key)
  GROUP BY 1, 2
)
SELECT COALESCE(s.month, r.month) AS month, COALESCE(s.category, r.category) AS category,
       s.sales, r.returns
FROM s FULL OUTER JOIN r ON s.month = r.month AND s.category = r.category;
```

Joining the two fact tables row to row instead would repeat each sale once per matching return, and the reverse (fan-out).

## Bridge tables

**Ragged hierarchy (unknown depth):** one row per ancestor-descendant pair, including each node with itself at depth 0.

| ancestor_key | descendant_key | depth |
|---|---|---|

Roll up everything under a manager: join facts on `descendant_key`, filter `ancestor_key` = the manager.

**Multivalued dimension (several values per fact row):** a group table maps a fact's group key to each member with a weight; weights per group sum to 1.

- Weighted sum: `SUM(f.amount * b.weight)` keeps the total whole.
- Unweighted sum: "impact" totals that intentionally count the fact once per member (they will not add up to the grand total; label them so).

## One Big Table and nested data

- An OBT pre-joins dimension attributes onto the fact, so joins run once at build time. It copies dimension values when built, so a dimension change appears only after a rebuild (or with versioned columns).
- Nested arrays of structs store a parent and its children in one row. **Unnesting two different arrays of the same row in one query** pairs every element of one with every element of the other: the result is a cross product and sums multiply. Unnest one array per subquery, aggregate, then join the results.
- Rule: model the star first; build an OBT from it for serving. An OBT alone only suits small use cases that need little flexibility.

## Integrity tests

Run after every load, before anyone reads (write-audit-publish). Each test returns rows only when something is wrong.

**Grain is unique:**

```sql
SELECT order_id, line_number, COUNT(*)
FROM fact_order_line
GROUP BY order_id, line_number
HAVING COUNT(*) > 1;
```

**No orphan keys (every fact key matches a dimension row):**

```sql
SELECT f.customer_key, COUNT(*)
FROM fact_order_line f
LEFT JOIN dim_customer d ON d.customer_key = f.customer_key
WHERE d.customer_key IS NULL
GROUP BY f.customer_key;
```

**Dimension key is unique** (two matches would double count):

```sql
SELECT customer_key FROM dim_customer GROUP BY customer_key HAVING COUNT(*) > 1;
```

**Type 2 ranges: no overlaps, no gaps, exactly one current row:**

```sql
WITH v AS (
  SELECT customer_nk, valid_from, valid_to,
         LEAD(valid_from) OVER (PARTITION BY customer_nk ORDER BY valid_from) AS next_from
  FROM dim_customer
)
SELECT customer_nk, valid_from, valid_to, next_from
FROM v
WHERE next_from IS NOT NULL AND next_from <> valid_to;   -- gap (>) or overlap (<)

SELECT customer_nk
FROM dim_customer
GROUP BY customer_nk
HAVING SUM(CASE WHEN is_current THEN 1 ELSE 0 END) <> 1;
```

**Totals reconcile** with the source, before and after each join step: compare row counts and the sum of each additive measure per load date. A fan-out or a dropped row changes a total without raising any error.

In dbt, the first three map to `unique`, `relationships` and `not_null` tests; the range and reconciliation checks become singular tests.
