# Query Performance Notes — `EXPLAIN ANALYZE`

This document walks through the execution plans for three of the more
advanced queries in this project (a window function over a CTE, a
double window-function filter, and a subquery-based threshold). The
goal isn't just to show queries run — it's to show they run
*efficiently*, and to demonstrate reading a PostgreSQL execution plan,
which is a skill distinct from writing correct SQL.

All three plans were captured against the fully-loaded database
(51,290 order rows, 1,590 customers, 10,768 products, 3,819 regions)
using `EXPLAIN ANALYZE`, which — unlike plain `EXPLAIN` — actually
**executes** the query and reports real timings alongside the
planner's cost estimates.

---

## 1. REGIONAL-02: Year-over-Year growth by region (window function over a CTE)

```
Sort  (cost=4764.33..4764.56 rows=92 width=75) (actual time=33.827..33.830 rows=13 loops=1)
  ->  Subquery Scan on region_growth (actual time=33.741..33.799 rows=13 loops=1)
        Filter: (region_growth.order_year = 2014)
        Rows Removed by Filter: 39
        ->  WindowAgg (actual time=33.733..33.794 rows=52 loops=1)
              ->  Sort (actual time=33.709..33.713 rows=52 loops=1)
                    Sort Key: region_yearly.region, region_yearly.order_year
                    ->  Subquery Scan on region_yearly (actual time=33.502..33.627 rows=52 loops=1)
                          ->  HashAggregate (actual time=33.501..33.623 rows=52 loops=1)
                                Group Key: r.region, EXTRACT(year FROM o.order_date)
                                ->  Hash Join (actual time=0.901..20.232 rows=51290 loops=1)
                                      Hash Cond: (o.region_key = r.region_key)
                                      ->  Seq Scan on orders o (actual time=0.006..3.533 rows=51290 loops=1)
                                      ->  Hash (actual time=0.876..0.876 rows=3819 loops=1)
                                            ->  Seq Scan on regions r (actual time=0.005..0.390 rows=3819 loops=1)
Planning Time: 0.733 ms
Execution Time: 34.341 ms
```

**Reading the plan (bottom to top — that's execution order):**
1. `Seq Scan on orders` + `Seq Scan on regions` → `Hash Join`: joins
   all 51,290 order rows to their region. A **sequential scan** is
   used here (not an index), which is actually the *correct* choice —
   this query needs essentially every row from `orders` (no selective
   `WHERE` on the base table), so an index would add overhead with no
   benefit. This is a good example of the planner correctly deciding
   an index isn't worth using, even though `idx_orders_region_key`
   exists (Step 4).
2. `HashAggregate` (Group Key: region, year) collapses 51,290 rows
   down to 52 (13 regions × 4 years) — this is where the real
   aggregation happens.
3. `Sort` + `WindowAgg`: `LAG()` requires rows sorted by
   `(region, order_year)` to compute "previous year" correctly — the
   sort is a real, visible cost here (rows must be ordered for the
   window function to know what "prior" means).
4. `Subquery Scan ... Filter (order_year = 2014)`: **the filter
   happens last**, discarding 39 of the 52 rows — confirming our fix
   from earlier (filtering before the window function ran was the
   original bug; this plan shows the corrected version filtering
   strictly after `WindowAgg` completes).

**Total execution time: 34.3ms** for a full aggregation + window
function + sort over the whole fact table — fast enough that no
further optimization is needed at this data volume, but the plan
confirms *why*: the expensive-looking `Sort` step operates on only 52
rows (post-aggregation), not 51,290.

---

## 2. CUSTOMER-05: High-revenue, low-margin customers (double `PERCENT_RANK()`)

```
Limit (actual time=33.249..33.265 rows=10 loops=1)
  ->  Subquery Scan on customer_metrics (actual time=33.248..33.263 rows=10 loops=1)
        Filter: (customer_metrics.margin_percentile >= 0.5)
        Rows Removed by Filter: 23
        ->  WindowAgg (actual time=33.242..33.259 rows=33 loops=1)
              Run Condition: (percent_rank() OVER (?) <= 0.1)
              ->  Sort (actual time=33.137..33.176 rows=795 loops=1)
                    Sort Key: (sum(o.sales)) DESC
                    ->  WindowAgg (actual time=32.525..32.842 rows=795 loops=1)
                          ->  Sort (actual time=32.414..32.457 rows=795 loops=1)
                                Sort Key: ((sum(o.profit) / NULLIF(sum(o.sales), 0))) DESC
                                ->  HashAggregate (actual time=31.762..32.118 rows=795 loops=1)
                                      Group Key: c.customer_name
                                      ->  Hash Join (actual time=0.418..16.662 rows=51290 loops=1)
Planning Time: 0.799 ms
Execution Time: 33.483 ms
```

**The interesting detail here: `Run Condition`.** PostgreSQL's
planner recognized that `percent_rank() <= 0.1` is a **monotonic**
condition on data already sorted by `SUM(sales) DESC` — once
`percent_rank()` exceeds 0.1 for a row, every subsequent row (in that
sort order) will too, so the planner can **stop early** instead of
computing `PERCENT_RANK()` for all 795 customers. This is a genuinely
useful PostgreSQL optimization (available since PG 17) worth knowing
about specifically because it only applies to monotonic window
functions ordered correctly — it wouldn't fire if the query asked for
`percent_rank() >= 0.9` while sorting `DESC`, for instance.

**Two window functions require two separate sorts** (one by revenue,
one by margin) — this is the real cost of the query (each `WindowAgg`
here is preceded by its own `Sort`), and it's an inherent cost of
asking a genuinely two-dimensional question (revenue rank AND margin
rank), not something to optimize away.

**Total execution time: 33.5ms** — comparable to REGIONAL-02, and for
the same underlying reason: the expensive-looking operations run on
795 aggregated customer rows, not the full 51,290-row fact table.

---

## 3. SALES-06: Loss-making products above average sales (subquery threshold)

```
Limit (actual time=45.368..45.374 rows=10 loops=1)
  CTE product_summary
    ->  HashAggregate (actual time=41.483..43.102 rows=3789 loops=1)
          Group Key: p.product_name, p.category
          ->  Hash Join (actual time=3.388..21.538 rows=51290 loops=1)
  InitPlan 2 (returns $1)
    ->  Aggregate (actual time=3.378..3.379 rows=1 loops=1)
          ->  CTE Scan on product_summary product_summary_1 (actual time=0.001..2.895 rows=3789 loops=1)
  ->  Sort (actual time=45.366..45.368 rows=10 loops=1)
        Sort Key: product_summary.total_profit
        ->  CTE Scan on product_summary (actual time=44.876..45.311 rows=218 loops=1)
              Filter: ((total_profit < 0) AND (total_sales > $1))
              Rows Removed by Filter: 3571
Planning Time: 0.916 ms
Execution Time: 46.270 ms
```

**`InitPlan 2` is the scalar subquery** (`SELECT AVG(total_sales)
FROM product_summary`) — PostgreSQL evaluates this **once** (`loops=1`)
and caches the result as `$1`, then reuses that single value as a
filter threshold for every row in the main query. This confirms what
was asserted in `docs/sql_analysis/01_executive_queries.md` for a
similar subquery pattern (EXEC-06): a scalar subquery referencing an
already-materialized CTE is computed once, not once per row — a
common beginner worry about subquery performance that this plan
directly addresses.

Note also that PostgreSQL scans the `product_summary` CTE **twice**
(once for the main filter, once inside `InitPlan 2` for the average)
— visible as two separate `CTE Scan` nodes. At this data volume
(3,789 products) this costs only a few milliseconds, but it's worth
knowing this pattern doesn't materialize the CTE once and reuse it
zero-cost — each reference re-scans it.

**Total execution time: 46.3ms** — the slowest of the three, mainly
because this query does genuinely more work: an aggregation to 3,789
product rows, a full scan of that result for the average, and a
second full scan for the final filter.

---

## Overall Takeaways

- All three queries complete in **under 50ms** against a 51,290-row
  fact table — no further optimization was needed at this data
  volume, but reading the plans confirms *why* (aggregation collapses
  the expensive operations down to a few hundred/thousand rows before
  any sorting or windowing happens).
- The planner correctly chose **sequential scans over index scans**
  in several places, because the queries need most or all rows from
  the base tables — a reminder that indexes speed up *selective*
  lookups, not full-table aggregations. The indexes built in Step 4
  (`idx_orders_order_date`, `idx_orders_customer_id`, etc.) matter
  most for queries with a selective `WHERE` clause, which none of
  these three advanced queries have.
- Scalar subqueries referencing an already-computed CTE are evaluated
  **once**, not per-row — confirmed directly in the plan via
  `InitPlan` / `loops=1`, not just asserted from general SQL knowledge.
