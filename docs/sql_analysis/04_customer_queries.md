# SQL Analysis — Marketing / Customer Team

Stakeholder context: who are our most valuable customers, and what's
our repeat purchase rate? Source file:
[`sql/queries/04_customer/customer_queries.sql`](../../sql/queries/04_customer/customer_queries.sql).

---

## CUSTOMER-01: Top 20 customers by lifetime value (CLV)

**Business Question:** Who are our highest-lifetime-value customers,
across their entire order history?

**SQL:** *(see source file — `SUM(sales)` per customer across all
orders)*

**Explanation:** This is the simplest possible CLV definition
(historical revenue per customer) — appropriate here since we're
working with a fixed historical dataset (2011–2014), not a live
system where a predictive CLV model would be more useful. The
definition is stated explicitly rather than left ambiguous — see
`docs/data_dictionary.md` for the formula.

**Output (top 5 of 20):**
| customer_name | segment | total_orders | lifetime_value | avg_order_value |
|---|---|---|---|---|
| Tom Ashbrook | Home Office | 30 | $40,488.09 | $1,349.60 |
| Tamara Chand | Corporate | 36 | $37,457.34 | $1,040.48 |
| Greg Tran | Consumer | 34 | $35,550.97 | $1,045.62 |
| Christopher Conant | Consumer | 39 | $35,187.09 | $902.23 |
| Sean Miller | Home Office | 28 | $35,170.97 | $1,256.11 |

**Business Insight:** The top 20 customers span all three segments —
CLV isn't concentrated in one customer type. But note Sean Miller
(#5 here) — CUSTOMER-05 reveals this customer is actually
**unprofitable** despite ranking top-5 in lifetime revenue, which
changes how marketing should treat this "valuable" customer.

---

## CUSTOMER-02: Repeat customer rate

**Business Question:** What percentage of customers have ordered more
than once?

**SQL:** *(see source file — CTE classifies each customer via `CASE`,
then aggregates)*

**Output:**
| customer_type | customer_count | pct_of_customers |
|---|---|---|
| One-Time | 10 | 0.63% |
| **Repeat** | **1,580** | **99.37%** |

**Business Insight:** This is a remarkably high repeat rate — only 10
of 1,590 customers ever ordered exactly once. This strongly suggests
GlobalMart's core challenge isn't customer retention (retention is
clearly not the problem) — it's **profitability per repeat customer**,
which is exactly what CUSTOMER-05 investigates next.

---

## CUSTOMER-03: Segment performance comparison

**Business Question:** Which segment (Consumer / Corporate / Home
Office) is most valuable, by revenue, profit, and order volume?

**SQL:** *(see source file)*

**Output:**
| segment | customer_count | revenue | profit_margin_pct | avg_order_value |
|---|---|---|---|---|
| Consumer | 818 | $6,507,952.31 | 11.51% | $496.64 |
| Corporate | 476 | $3,824,698.96 | 11.54% | $498.46 |
| Home Office | 296 | $2,309,855.98 | **11.99%** | $492.82 |

**Business Insight:** All three segments perform remarkably
similarly — margin varies by less than half a percentage point across
all three (11.51–11.99%). Consumer is the largest by both customer
count and revenue, but there's no segment that stands out as
strategically superior on the data alone — segment targeting should
be driven by acquisition cost or other factors outside this dataset,
not by profitability differences, since there essentially aren't any.

---

## CUSTOMER-04: Purchase frequency distribution

**Business Question:** How many customers order once, a few times, or
many times?

**SQL:** *(see source file — `CASE` bucketing order counts)*

**Output:**
| frequency_bucket | customer_count |
|---|---|
| 1 order | 10 |
| 2–5 orders | 306 |
| 6–10 orders | 436 |
| **11+ orders** | **838** |

**Business Insight:** **838 of 1,590 customers (52.7%) have placed 11
or more orders** — over half the customer base is a genuine
"regular." Combined with the 99.37% repeat rate from CUSTOMER-02,
GlobalMart's customer base is fundamentally a loyal, repeat-purchase
business, not a one-time-transaction retailer — this should shape how
marketing thinks about lifetime value versus acquisition spend.

---

## CUSTOMER-05: High-revenue, disproportionately low-margin customers

**Business Question:** Are there "big spender" customers who look
valuable by revenue but are actually low-margin — worth a different
account strategy than pure revenue ranking suggests?

**SQL:** *(see source file — `PERCENT_RANK()` used twice: once for
revenue standing, once for margin standing, then intersected)*

**Explanation:** `PERCENT_RANK()` returns a value from 0 to 1
representing relative standing in the distribution — filtering to
`revenue_percentile <= 0.10 AND margin_percentile >= 0.50` isolates
customers who are top-10% by revenue but bottom-half by margin,
answering a genuinely two-dimensional question that a single `ORDER
BY` could not.

**Output (top 5 of 10):**
| customer_name | revenue | profit | margin_pct |
|---|---|---|---|
| **Sean Miller** | $35,170.97 | **−$409.72** | **−1.16%** |
| Bart Watters | $32,310.46 | $3,595.87 | 11.13% |
| Natalie Fritzler | $31,781.29 | $1,542.87 | 4.85% |
| ... | ... | ... | ... |
| **Becky Martin** | $27,170.01 | **−$1,096.92** | **−4.04%** |

**Business Insight:** This directly overturns the CLV ranking from
CUSTOMER-01: **Sean Miller, a top-5 customer by lifetime revenue, is
actually losing GlobalMart money** (−1.16% margin), and Becky Martin
(also high-revenue) is losing even more (−4.04%). Pure revenue-based
account prioritization (the naive approach) would have both of these
customers flagged as VIPs; the real picture is they need a discounting
or pricing conversation, not a loyalty reward. This is the single
clearest example in the whole project of why margin, not just
revenue, must drive customer strategy.

---

## CUSTOMER-06: Average order value by segment and year

**Business Question:** Is average order value growing over time, and
does that trend differ by segment?

**SQL:** *(see source file)*

**Output (abbreviated — Consumer segment):**
| segment | order_year | avg_order_value |
|---|---|---|
| Consumer | 2011 | $496.90 |
| Consumer | 2012 | $512.52 |
| Consumer | 2013 | $503.28 |
| Consumer | 2014 | $481.18 |

**Business Insight:** Unlike total revenue (which grew 18–27% every
year per EXEC-02), **average order value is essentially flat across
all four years and all three segments** (roughly $460–$520
throughout). This is an important nuance for leadership: GlobalMart's
revenue growth has been driven by **more orders**, not by customers
spending more per order — a meaningfully different growth story that
changes what "keep doing what's working" should mean.
