# Query Catalog

A single-page reference summarizing all 30 SQL queries: what SQL
concepts each demonstrates, how difficult it is to write correctly,
how long it actually takes to run (measured, not estimated — see
[`python/scripts/benchmark_queries.py`](../../python/scripts/benchmark_queries.py)),
and how to position each one if asked about it in an interview.

**Execution times were measured with `EXPLAIN ANALYZE` against the
fully-loaded database** (51,290 orders / 1,590 customers / 10,768
products / 3,819 regions) — see the full run log in
[`query_performance_notes.md`](query_performance_notes.md) for the
three queries examined in execution-plan depth.

| ID | Title | Difficulty | Key SQL Concepts | Exec. Time | Interview Level |
|---|---|---|---|---|---|
| EXEC-01 | Company-wide performance snapshot | Beginner | Aggregation, `NULLIF` divide-by-zero guard | 136.75 ms | Junior |
| EXEC-02 | Year-over-Year revenue growth | Intermediate | CTE, `LAG()` window function | 23.63 ms | Mid |
| EXEC-03 | Revenue/profit by category & year | Beginner | `JOIN`, multi-column `GROUP BY` | 52.12 ms | Junior |
| EXEC-04 | Quarterly revenue trend | Beginner | `DATE_TRUNC` | 24.09 ms | Junior |
| EXEC-05 | Best/worst sub-categories by margin | Intermediate | CTE, dual `RANK()`, `CASE` | 28.82 ms | Mid |
| EXEC-06 | Market contribution to total revenue | Intermediate | Scalar subquery | 35.48 ms | Mid |
| SALES-01 | Negative-margin sub-categories | Beginner | `GROUP BY` + `HAVING` | 31.33 ms | Junior |
| SALES-02 | Discount bracket vs. margin | Intermediate | `CASE` bucketing a continuous value | 22.39 ms | Mid |
| SALES-03 | Profitability by ship mode | Beginner | Aggregation, ratio calculation | 17.14 ms | Junior |
| SALES-04 | Order priority vs. margin | Intermediate | `CASE` inside `ORDER BY` (custom sort) | 115.98 ms | Mid |
| SALES-05 | Top 10 products by profit | Intermediate | CTE, `RANK()`, `LIMIT` | 40.98 ms | Mid |
| SALES-06 | Loss-making high-volume products | Advanced | CTE, scalar subquery as dynamic threshold | 40.87 ms | Senior |
| REGIONAL-01 | Revenue ranked within market | Intermediate | `DENSE_RANK() OVER (PARTITION BY ...)` | 29.17 ms | Mid |
| REGIONAL-02 | YoY growth by region | Advanced | `LAG()` partitioned, 2-layer CTE (bug found & fixed here) | 34.78 ms | Senior |
| REGIONAL-03 | Top customer per region | Advanced | `ROW_NUMBER() OVER (PARTITION BY ...)` | 60.20 ms | Senior |
| REGIONAL-04 | Top 10 cities by revenue | Beginner | Multi-column `GROUP BY`, `ORDER BY ... LIMIT` | 122.47 ms | Junior |
| REGIONAL-05 | Region margin vs. company average | Advanced | Scalar subquery used twice for a benchmark comparison | 50.02 ms | Senior |
| REGIONAL-06 | Region share of its market | Advanced | Nested window aggregate `SUM(SUM()) OVER (PARTITION BY ...)` | 26.92 ms | Senior |
| CUSTOMER-01 | Top 20 customers by CLV | Beginner | `JOIN`, aggregation, `LIMIT` | 98.58 ms | Junior |
| CUSTOMER-02 | Repeat customer rate | Intermediate | CTE, `CASE` classification, scalar subquery for a rate | 69.09 ms | Mid |
| CUSTOMER-03 | Segment performance comparison | Beginner | `JOIN`, multi-metric aggregation | 110.90 ms | Junior |
| CUSTOMER-04 | Purchase frequency distribution | Intermediate | CTE, `CASE` bucketing | 66.95 ms | Mid |
| CUSTOMER-05 | High-revenue, low-margin customers | Advanced | Dual `PERCENT_RANK()`, two-dimensional filtering | 34.49 ms | Senior |
| CUSTOMER-06 | AOV by segment and year | Beginner | `JOIN`, multi-column `GROUP BY` | 156.56 ms | Junior |
| FIN-01 | Average Order Value by year | Beginner | Aggregation with `COUNT(DISTINCT ...)` | 110.23 ms | Junior |
| FIN-02 | Shipping cost efficiency by market | Intermediate | `JOIN`, ratio + per-order metrics | 107.49 ms | Mid |
| FIN-03 | Monthly revenue moving average | Advanced | `AVG() OVER (ROWS BETWEEN ... )` window frame | 22.34 ms | Senior |
| FIN-04 | Estimated cost of discounting | Advanced | `CASE` with an algebraic formula, disclosed estimation methodology | 30.66 ms | Senior |
| FIN-05 | Ship mode vs. order priority | Intermediate | Window aggregate `SUM(COUNT()) OVER (PARTITION BY ...)` for within-group % | 15.87 ms | Mid |
| FIN-06 | Quarterly profit margin trend | Beginner | `DATE_TRUNC`, ratio aggregation | 24.02 ms | Junior |

## Summary Statistics

- **30 queries total** — 10 Beginner, 11 Intermediate, 9 Advanced
- **Average execution time: 58.0 ms** (fastest: FIN-05 at 15.9ms;
  slowest: CUSTOMER-06 at 156.6ms — all comfortably under 200ms
  against 51,290+ fact rows, with no query requiring optimization
  beyond the indexes already established in Step 4)
- **9 window-function queries** across 5 different window function
  types (`LAG`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, `PERCENT_RANK`,
  plus a moving-average frame and two nested window aggregates)
- **1 documented bug found and fixed** during development
  (REGIONAL-02 — filtering before a window function executed)

## How to Talk About Difficulty Levels in an Interview

- **Beginner** queries prove SQL fluency — joins, grouping, filtering.
  Don't undersell these; a clean, correctly-guarded (`NULLIF`)
  aggregation query is still a real skill, not just boilerplate.
- **Intermediate** queries (CTEs, single window functions, `CASE`
  logic) are where most working analysts spend most of their time —
  this is the bulk of real day-to-day SQL work.
- **Advanced** queries (partitioned window functions, dynamic
  subquery thresholds, moving-average frames) are the ones worth
  walking through in detail if asked "show me something more
  complex" — REGIONAL-02 in particular is a strong answer to "tell me
  about a SQL bug you found," since it's a real, subtle, well-known
  category of mistake (filter-before-window-function ordering) that
  many working analysts have made at least once.
