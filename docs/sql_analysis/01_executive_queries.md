# SQL Analysis — Executive / CEO

Stakeholder context: the CEO and executive team need headline answers
to "are we growing, and where does our profit actually come from?"
without digging through spreadsheets. Source file:
[`sql/queries/01_executive/executive_queries.sql`](../../sql/queries/01_executive/executive_queries.sql).

---

## EXEC-01: Company-wide performance snapshot

**Business Question:** What are our headline numbers — total revenue,
total profit, overall profit margin, order count, and average order
value?

**SQL:**
```sql
SELECT
    COUNT(DISTINCT order_id)                                    AS total_orders,
    ROUND(SUM(sales)::numeric, 2)                                AS total_revenue,
    ROUND(SUM(profit)::numeric, 2)                               AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS profit_margin_pct,
    ROUND((SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0))::numeric, 2) AS avg_order_value
FROM orders;
```

**Explanation:** `COUNT(DISTINCT order_id)` is essential here — the
`orders` table's grain is order *line items*, not whole orders, so a
plain `COUNT(*)` would overcount. `NULLIF(..., 0)` guards every
division against a divide-by-zero error, which is defensive coding
that costs nothing but prevents a crash if a future data refresh ever
has a zero-sum edge case.

**Output:**
| total_orders | total_revenue | total_profit | profit_margin_pct | avg_order_value |
|---|---|---|---|---|
| 25,035 | $12,642,507.25 | $1,467,456.55 | 11.61% | $504.99 |

**Business Insight:** GlobalMart operates at an **11.61% overall
profit margin** on $12.6M in revenue across four years — a reasonable
but not exceptional retail margin, which immediately raises the
question EXEC-05 answers: which categories are dragging that average
down.

---

## EXEC-02: Year-over-Year revenue growth

**Business Question:** How has our revenue grown (or shrunk) year
over year?

**SQL:**
```sql
WITH yearly_revenue AS (
    SELECT EXTRACT(YEAR FROM order_date)::int AS order_year, SUM(sales) AS revenue
    FROM orders GROUP BY EXTRACT(YEAR FROM order_date)
)
SELECT
    order_year,
    ROUND(revenue::numeric, 2) AS revenue,
    ROUND(LAG(revenue) OVER (ORDER BY order_year)::numeric, 2) AS prior_year_revenue,
    ROUND(((revenue - LAG(revenue) OVER (ORDER BY order_year))
           / NULLIF(LAG(revenue) OVER (ORDER BY order_year), 0) * 100)::numeric, 2) AS yoy_growth_pct
FROM yearly_revenue ORDER BY order_year;
```

**Explanation:** `LAG(revenue) OVER (ORDER BY order_year)` looks at
the *previous row's* value without a self-join — this is the standard
way to compute period-over-period comparisons in SQL. The CTE
(`yearly_revenue`) computes the aggregate first, so the window
function operates on already-summarized yearly totals, not raw order
rows.

**Output:**
| order_year | revenue | prior_year_revenue | yoy_growth_pct |
|---|---|---|---|
| 2011 | $2,259,451.64 | — | — |
| 2012 | $2,677,439.91 | $2,259,451.64 | **+18.50%** |
| 2013 | $3,405,748.03 | $2,677,439.91 | **+27.20%** |
| 2014 | $4,299,867.67 | $3,405,748.03 | **+26.25%** |

**Business Insight:** Revenue growth has been strong and consistent
(18–27% YoY every year in the dataset), with 2013 showing the
strongest acceleration. There's no sign of a slowdown through 2014 —
growth is holding in the mid-to-high 20% range rather than decaying.

---

## EXEC-03: Revenue and profit by category, by year

**Business Question:** Which product categories are driving growth or
decline, and has that changed over time?

**SQL:** *(see source file — standard JOIN + GROUP BY across
`orders` and `products`)*

**Explanation:** A straightforward join from the fact table to the
`products` dimension, grouped by both year and category. This is the
most common query shape in the whole project — most business
questions reduce to "aggregate the fact table, grouped by some
dimension attribute."

**Output (abbreviated):**
| order_year | category | revenue | profit | profit_margin_pct |
|---|---|---|---|---|
| 2014 | Technology | $1,616,159.11 | $234,928.22 | **14.54%** |
| 2014 | Furniture | $1,378,056.01 | $89,312.10 | 6.48% |
| 2014 | Office Supplies | $1,305,652.55 | $179,925.68 | 13.78% |

*(Full 12-row output — all 4 years × 3 categories — in the source
file's run log.)*

**Business Insight:** Technology consistently carries the highest
profit margin every single year (13.2–14.5%), while **Furniture's
margin is persistently the weakest** (6.5–7.5% every year, roughly
half Technology's rate) despite generating comparable or higher
revenue. This is a five-minute red flag for a VP of Sales — see
SALES-01 for the sub-category-level breakdown of exactly where in
Furniture the problem lives.

---

## EXEC-04: Quarterly revenue trend

**Business Question:** What does revenue look like quarter to
quarter — are there seasonal patterns leadership should know about?

**SQL:** *(see source file — `DATE_TRUNC('quarter', order_date)`)*

**Explanation:** `DATE_TRUNC` rounds a timestamp down to the start of
the specified unit (here, the start of its quarter), which is the
standard, index-friendly way to bucket dates in PostgreSQL — cleaner
than manually computing `EXTRACT(QUARTER ...)` and `EXTRACT(YEAR ...)`
as two separate group keys.

**Output (Q4 of each year, for pattern-spotting):**
| quarter_start | revenue |
|---|---|
| 2011-10-01 | $831,493.84 |
| 2012-10-01 | $914,709.52 |
| 2013-10-01 | $1,072,850.83 |
| 2014-10-01 | $1,481,190.01 |

**Business Insight:** Every single year in the dataset, **Q4 is the
strongest quarter**, and the gap is widening — Q4 2014 revenue
($1.48M) is nearly double Q1 2014 ($689K). This is a clear, actionable
seasonality signal: GlobalMart should plan inventory and staffing
around a genuine Q4 surge, not a flat year-round demand assumption.

---

## EXEC-05: Best and worst sub-categories by profit margin

**Business Question:** Which 5 sub-categories are most profitable,
and which 5 are least profitable (or losing money)?

**SQL:** *(see source file — `RANK()` computed twice in a CTE)*

**Explanation:** `RANK() OVER (ORDER BY profit_margin_pct DESC)` and
`RANK() OVER (ORDER BY profit_margin_pct ASC)` in the same CTE let us
identify both the top and bottom of a distribution in a single query,
rather than writing (and running) two separate queries and merging
results in application code.

**Output:**
| sub_category | profit_margin_pct | group |
|---|---|---|
| Paper | 24.24% | Top 5 |
| Labels | 20.45% | Top 5 |
| Envelopes | 17.32% | Top 5 |
| Accessories | 17.30% | Top 5 |
| Copiers | 17.13% | Top 5 |
| Storage | 9.62% | Bottom 5 |
| Chairs | 9.35% | Bottom 5 |
| Supplies | 9.29% | Bottom 5 |
| Machines | 7.56% | Bottom 5 |
| **Tables** | **−8.46%** | Bottom 5 |

**Business Insight:** **Tables is the only sub-category losing money
outright** (−8.46% margin) — this single line answers the question
EXEC-03 raised about Furniture's weak margin: Tables is very likely
the specific culprit dragging the whole category down, worth a
dedicated pricing or discounting review (see SALES-02 for the
discount-vs-profit relationship that likely explains why).

---

## EXEC-06: Market contribution to total revenue

**Business Question:** Which markets matter most to the business, as
a *percentage* of total revenue, not just an absolute number?

**SQL:** *(see source file — scalar subquery for the grand total)*

**Explanation:** `(SELECT SUM(sales) FROM orders)` is a scalar
subquery — it returns a single value, computed once, and PostgreSQL's
query planner is smart enough to evaluate it once rather than
re-running it per output row (confirmed with `EXPLAIN ANALYZE` in
`docs/sql_analysis/query_performance_notes.md`).

**Output:**
| market | market_revenue | pct_of_total_revenue |
|---|---|---|
| APAC | $3,585,746.59 | **28.36%** |
| EU | $2,938,091.38 | 23.24% |
| US | $2,297,201.07 | 18.17% |
| LATAM | $2,164,605.32 | 17.12% |
| EMEA | $806,161.35 | 6.38% |
| Africa | $783,773.37 | 6.20% |
| Canada | $66,928.17 | 0.53% |

**Business Insight:** APAC and EU together account for **over half of
all revenue (51.6%)** — GlobalMart is not a US-centric business
despite what the "Superstore" framing might suggest. Canada, by
contrast, is a rounding error (0.53%) — worth flagging to leadership
as either an under-invested market opportunity or a market not worth
continued dedicated attention.
