---
name: dimensional-modeling
description: Designs and reviews analytical data models with Kimball dimensional modeling (business process, grain, facts and dimensions, star schemas, conformed dimensions and the bus matrix), plus normalization, slowly changing dimensions (SCD types 0-3 and snapshots), surrogate keys, transaction, snapshot and factless facts, measure additivity, bridge tables, One Big Table and integrity tests. Use when designing a warehouse or dbt mart, declaring a fact table's grain, choosing an SCD type, loading type 2 dimensions or facts idempotently, totals double count or fan out after a join, comparing Kimball vs Inmon vs medallion layers, or reviewing a data model for correctness.
---

# Dimensional modeling: grain first, then facts and dimensions

Source: distilled from the Data Modeling course on [LDEFF](https://ldeff.io). SCD and loading patterns are in [references/history-and-loading.md](references/history-and-loading.md); patterns and integrity tests (with SQL) are in [references/patterns-and-tests.md](references/patterns-and-tests.md).

## Why model at all

A model pins down the entities, their relationships and the formula for each metric, so all consumers see one consistent number and build from shared parts. Transaction systems (OLTP) are normalized for fast, concurrent writes; analytics (OLAP) is shaped for reading history, which is why warehouses denormalize into stars.

Work at three levels and keep them separate: **conceptual** (business entities and relationships, business words only), **logical** (attributes, keys, cardinality, no engine), **physical** (the storage choices for a specific engine; changes speed and cost, never meaning).

## Workflow: design a star (the four steps)

1. **Pick the business process** by starting from the questions and KPIs the business needs answered, not from whatever tables the source exposes. One process (orders, shipments, payments) gives one fact table.
2. **Declare the grain:** one sentence saying what one fact row means ("one row per invoice line", "one row per account per day"). Confirm with the source owners that the source can deliver it. Go as granular as the source allows: detail can be summarized later, but a summary can never be broken back into detail.
3. **Choose the dimensions** that describe that grain: who, what, where, when, how, why. Every dimension must have exactly one value per fact row at this grain.
4. **Identify the facts (measures)** true to the grain, and classify each as additive, semi-additive or non-additive.

## Quick checks

| Situation | Rule |
|---|---|
| A measure belongs to a coarser level (order shipping fee on order lines) | Mixed grain: it will be summed once per line. Allocate it to lines or put it in an order-level fact |
| Balance, inventory, headcount | Semi-additive: sums across entities, never across time; take the period-end value or the average |
| Ratio, percentage, unit price | Non-additive: store the additive numerator and denominator, sum them, divide last |
| Two facts joined on a shared dimension | Fan-out inflates totals. Query each fact separately, group by conformed attributes, then merge (drill-across) |
| Source ID used as the dimension key | Use a warehouse-owned surrogate key; source keys get reused, reformatted and merged |
| Missing dimension value on a fact | Point to a reserved "Unknown" row; use a distinct "Not applicable" row when no value can exist. Never null foreign keys |
| Order number with nothing else to describe | Degenerate dimension: keep it on the fact, no table |
| One date table used as order date and ship date | Role-playing dimension: join it once per role, with role-specific column names (views help) |
| Fixed hierarchy (product, subcategory, category) | Flatten into columns of one dimension; snowflaking adds joins for no new information |
| Org chart or any hierarchy of unknown depth | Bridge table of ancestor-descendant pairs with depth |
| Fact row linked to many dimension rows (several diagnoses per claim) | Bridge table with weights that sum to 1 per fact row |

## Choosing a fact table type

- **Transaction:** one row per event, inserted once. The default.
- **Periodic snapshot:** a row for every entity in every period, including periods with no activity. For balances and levels.
- **Accumulating snapshot:** one row per process instance (an order's life), updated as milestones happen, one date key per milestone. For lag and pipeline questions.
- **Factless:** rows with no measures, recording that something happened or was eligible (attendance, promotion coverage). Count rows, or compare coverage with what actually happened.

## History: which SCD type

- **Type 0:** never changes (original value kept).
- **Type 1:** overwrite. Simple, but history is restated with the new value, so earlier totals grouped by that attribute shift.
- **Type 2:** new row with a new surrogate key and a validity range. Facts keep the context that was true when they happened. The default for attributes people group history by.
- **Type 3:** a prior-value column, for a few planned attributes where users want both old and new views.
- **Snapshot dimension:** a full dated copy per load; simplest to load, but changes between loads are lost.

Choose per attribute by asking: "Should last year's numbers move when this attribute changes?" Yes means type 1; no means type 2. See [references/history-and-loading.md](references/history-and-loading.md).

## Architecture choices

- **Kimball:** deliver star schemas process by process; integrate through conformed dimensions planned on a **bus matrix** (processes as rows, dimensions as columns). Delivers fast, integrates progressively.
- **Inmon:** integrate everything into a normalized (3NF) enterprise warehouse first, then build marts from it. One integrated view, slower first delivery. The two combine well: normalized core, stars on top.
- **Medallion (bronze/silver/gold)** organizes where data is refined; it does not decide table shape. A star usually lives in gold.
- **One Big Table:** a fact with dimension attributes pre-joined. Fast and simple to query, but it freezes dimension values at build time. Build the star first and the OBT on top as a serving table.

## Always test the model

Modeling mistakes fail silently: the queries still run. After every load, check that grain columns are unique, every fact key matches exactly one dimension row, type 2 ranges have no gaps or overlaps and one current row, and totals reconcile with the source before and after joins. SQL for each test is in [references/patterns-and-tests.md](references/patterns-and-tests.md).
