# SQL Business Analysis — Index

30 business-focused SQL queries, organized by **stakeholder**, not by
SQL feature — because that's how a real analytics team organizes its
work: around who's asking, not around which clause is used. Every
query includes its Business Question, SQL, a plain-language
Explanation, real Output (run against the live database), and a
Business Insight.

| Group | Stakeholder | Queries | Link |
|---|---|---|---|
| 1 | CEO / Executive Team | 6 | [01_executive_queries.md](01_executive_queries.md) |
| 2 | VP of Sales | 6 | [02_sales_queries.md](02_sales_queries.md) |
| 3 | Regional Sales Managers | 6 | [03_regional_queries.md](03_regional_queries.md) |
| 4 | Marketing / Customer Team | 6 | [04_customer_queries.md](04_customer_queries.md) |
| 5 | Operations / Finance | 6 | [05_operations_finance_queries.md](05_operations_finance_queries.md) |

Plus: [query_performance_notes.md](query_performance_notes.md) —
`EXPLAIN ANALYZE` walkthroughs for 3 advanced queries (window
functions, double window-function filtering, subquery thresholds),
demonstrating how to read a PostgreSQL execution plan, not just write
correct SQL.

Plus: [query_catalog.md](query_catalog.md) — all 30 queries
summarized in one table with difficulty level, SQL concepts,
**measured** execution time (via
[`benchmark_queries.py`](../../python/scripts/benchmark_queries.py)),
and interview-level positioning.

## SQL Features Demonstrated (for reference — not how this is organized)

Across the 30 queries: `JOIN` (all groups), `GROUP BY` + `HAVING`
(SALES-01), `CASE` for bucketing and custom sort order (SALES-02,
SALES-04, CUSTOMER-04), CTEs (most groups), window functions —
`LAG()` (EXEC-02, REGIONAL-02), `RANK()`/`DENSE_RANK()` (EXEC-05,
REGIONAL-01), `ROW_NUMBER()` (REGIONAL-03), `PERCENT_RANK()`
(CUSTOMER-05), moving-average window frames (FIN-03) — scalar
subqueries (EXEC-06, REGIONAL-05, SALES-06), and `DATE_TRUNC` /
`EXTRACT` for time-based grouping (most groups).

## The Three Biggest Findings Across All 30 Queries

1. **Discounting above 20% is actively destroying profit**
   (SALES-02): the 30%+ discount bracket runs a **−51.27% margin**
   and accounts for a $793,530 loss — more than half of total company
   profit — concentrated in over 10,000 line items.
2. **High revenue does not mean high value** (CUSTOMER-05): two
   top-20 lifetime-value customers (Sean Miller, Becky Martin) are
   actually **losing GlobalMart money**, which a naive revenue-only
   ranking (CUSTOMER-01) would never surface.
3. **Growth is coming from volume, not spend-per-order** (FIN-01,
   CUSTOMER-06): Average Order Value has stayed flat (~$500) across
   four years and every segment, while revenue nearly doubled purely
   from order count growth — a materially different growth story than
   "customers are spending more."
