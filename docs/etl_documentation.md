# ETL Documentation — GlobalMart Sales Analytics

This document describes the ETL (Extract, Transform, Load) pipeline
that moves data from the cleaned CSV into the PostgreSQL `globalmart`
schema. For the code itself, see
[`python/scripts/load_to_postgres.py`](../python/scripts/load_to_postgres.py).
For the schema being loaded into, see
[`docs/architecture/erd.md`](architecture/erd.md).

## Pipeline Overview

```mermaid
flowchart TD
    A[EXTRACT<br/>Read orders_cleaned.csv] --> B[TRANSFORM<br/>Derive customers/products/regions<br/>dimension frames]
    B --> C[LOAD<br/>Single transaction begins]
    C --> C1[TRUNCATE all 4 tables<br/>RESTART IDENTITY CASCADE]
    C1 --> C2[COPY customers]
    C2 --> C3[COPY products]
    C3 --> C4[COPY regions]
    C4 --> C5[Read back surrogate keys<br/>within same transaction]
    C5 --> C6[Merge keys onto fact rows]
    C6 --> C7[COPY orders]
    C7 --> D[VALIDATE<br/>row counts + referential integrity]
    D -->|all checks pass| E[COMMIT]
    D -->|any check fails| F[ROLLBACK<br/>zero partial state]
```

## Design Decisions and Why

### 1. One transaction spans the entire load, not one per table

All four `TRUNCATE`+`COPY` operations happen inside a single
psycopg2 transaction (`autocommit = False`). This matters because
`orders` depends on surrogate keys (`product_key`, `region_key`)
generated when `products`/`regions` are loaded — if the pipeline
failed partway through orders after already committing the dimension
tables, the database would be left in a state where dimensions exist
but the fact table doesn't match them, or matches them incompletely.
Wrapping everything in one transaction means the database is either
fully updated or entirely unchanged — never partially.

### 2. Bulk loading via PostgreSQL's `COPY` protocol, not row-by-row INSERT

For 51,290+ rows, `INSERT`-per-row (or even `executemany`) is
meaningfully slower than `COPY`, which is PostgreSQL's native
bulk-loading mechanism. The full load (1,590 customers + 10,768
products + 3,819 regions + 51,290 orders = 67,467 rows) completes in
under 2 seconds using `COPY`.

### 3. Idempotent re-runs via `TRUNCATE ... RESTART IDENTITY CASCADE`

The pipeline truncates all four tables at the start of its
transaction (inside the same transaction as everything else — so
even the truncation itself is undone if a later stage fails). This
means running the script twice in a row produces the exact same end
state both times, rather than silently doubling the data. This was
verified directly: running the pipeline twice back-to-back produced
identical row counts (1,590 / 10,768 / 3,819 / 51,290) both times.

### 4. Validation happens BEFORE commit, not after

After loading, the pipeline checks:
- Row counts in each table match what was expected to be loaded
  (computed from the source dataframe, not a hardcoded number)
- Every `orders.customer_id`, `orders.product_key`, and
  `orders.region_key` resolves to a real row in its dimension table
  (an explicit `LEFT JOIN ... WHERE ... IS NULL` orphan check)

If any check fails, the pipeline raises an exception, which triggers
`rollback()` — the entire transaction (including the earlier
`TRUNCATE` and all `COPY` operations) is undone. This was tested
directly (see `python/tests/test_load_to_postgres.py`,
`test_transaction_rolls_back_completely_on_validation_failure`) by
deliberately forcing a failure and confirming the row count afterward
exactly matched the row count before the attempt.

## A Real Bug Found and Fixed During Development

The first full pipeline run failed its own validation gate: 811
order rows couldn't resolve a `product_key`. Root cause: one real
product name in the dataset — *"HP Designjet T520 Inkjet Large Format
Printer - 24" Color"* — contains a literal double-quote character.
The initial `COPY` implementation used `FORMAT text`, which doesn't
understand CSV-style quote-escaping (where a field containing a quote
gets wrapped in quotes with the internal quote doubled). That format
mismatch corrupted the value on load: what landed in the `products`
table wasn't byte-for-byte identical to what was in the source
dataframe, so a later exact-string join against it failed for that
product and 147 others sharing similar characters.

**Fix:** switched `COPY` to `FORMAT csv`, which correctly implements
the same RFC 4180 quoting convention pandas' `to_csv()` uses by
default — the two sides now agree on how special characters are
encoded.

**Why this is worth documenting rather than just fixing quietly:**
this is exactly the kind of bug that's easy to miss if you only test
with "clean" sample data. It surfaced here specifically *because* the
pipeline validates referential integrity before committing — a
pipeline without that gate would have silently loaded 148 subtly
wrong product names and 811 orders pointing at the wrong product,
with every KPI and chart built on top of them looking completely
normal while being quietly incorrect.

## How to Run This Pipeline

```bash
# 1. Ensure PostgreSQL is running and the schema exists (Step 4):
psql -U postgres -d sales_analytics -f sql/schema/01_create_tables.sql
psql -U postgres -d sales_analytics -f sql/schema/02_create_indexes.sql

# 2. Ensure cleaned data exists (Step 3):
python python/scripts/clean_data.py

# 3. Run the ETL load:
python python/scripts/load_to_postgres.py
```

Expected final state: `customers` = 1,590 rows, `products` = 10,768
rows, `regions` = 3,819 rows, `orders` = 51,290 rows, with a
`Transaction COMMITTED` log line and zero orphaned foreign keys
reported.

## Verification Checklist (what proves this pipeline actually works)

- [x] Full run completes and commits successfully
- [x] Row counts match source data exactly (validated automatically, not just visually)
- [x] Re-running the pipeline twice produces identical results (idempotency)
- [x] Deliberately breaking the load mid-transaction and confirming full rollback (not just "no error")
- [x] A real data-encoding bug was caught by the pipeline's own validation gate, not discovered later downstream
- [x] 19/19 automated tests passing (`pytest python/tests/`)
