# SQL Analysis — Operations / Finance

Stakeholder context: what does shipping cost us relative to revenue,
and what are our core financial trend metrics? Source file:
[`sql/queries/05_operations_finance/operations_finance_queries.sql`](../../sql/queries/05_operations_finance/operations_finance_queries.sql).

---

## FIN-01: Average Order Value, overall and by year

**Business Question:** What is our AOV, and is it trending up or down?

**SQL:** *(see source file)*

**Output:**
| order_year | order_count | avg_order_value |
|---|---|---|
| 2011 | 4,440 | $508.89 |
| 2012 | 5,343 | $501.11 |
| 2013 | 6,721 | $506.73 |
| 2014 | 8,531 | $504.03 |

**Business Insight:** Confirms CUSTOMER-06's segment-level finding at
the company level: AOV has stayed **essentially flat (within a $8
band) for four straight years** while order count nearly doubled
(4,440 → 8,531). Growth has been driven entirely by order volume, not
by customers spending more per transaction.

---

## FIN-02: Shipping cost efficiency by market

**Business Question:** Which markets have the highest shipping cost
burden relative to revenue?

**SQL:** *(see source file)*

**Output:**
| market | shipping_pct_of_revenue | avg_shipping_cost_per_order |
|---|---|---|
| Africa | 11.25% | $39.49 |
| Canada | 11.07% | $36.84 |
| EMEA | 10.96% | $35.90 |
| LATAM | 10.82% | $45.57 |
| **APAC** | 10.80% | **$71.21** |
| **EU** | 10.53% | **$67.37** |
| US | 10.37% | $47.55 |

**Business Insight:** Shipping cost *as a percentage of revenue* is
fairly consistent across markets (10.4–11.3%) — but the **absolute
average shipping cost per order in APAC ($71.21) and EU ($67.37) is
roughly double the US ($47.55)**. Since the percentage is similar
despite very different dollar amounts, this likely reflects APAC/EU
orders being larger on average, not disproportionately expensive
shipping — worth confirming with logistics before assuming a cost
problem exists.

---

## FIN-03: Monthly revenue trend with 3-month moving average

**Business Question:** Smooth out month-to-month noise — what's the
underlying revenue trend?

**SQL:** *(see source file — `AVG(revenue) OVER (ORDER BY month_start
ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)`)*

**Explanation:** This is a **window frame**, not just a window
function — `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` explicitly
defines a 3-row sliding window (current month + 2 prior months) that
moves down the result set. This is meaningfully different from a
simple `AVG() OVER (PARTITION BY ...)`, which would average an entire
partition rather than a moving subset — the frame clause is what
makes it a *moving* average.

**Output (final 3 months, showing the smoothing effect near a peak):**
| month_start | revenue | moving_avg_3mo |
|---|---|---|
| 2014-10-01 | $422,766.85 | $453,514.81 |
| 2014-11-01 | $555,279.30 | $486,401.19 |
| 2014-12-01 | $503,143.86 | $493,730.00 |

**Business Insight:** The moving average confirms EXEC-04's quarterly
Q4 seasonality finding at monthly granularity — November 2014
($555K) is the single highest revenue month in the dataset, and the
3-month average through year-end (~$490K) is roughly double the
company's monthly average early in the dataset (~$95–115K in early
2011). This level of detail is useful for finance's monthly
forecasting, not just quarterly planning.

---

## FIN-04: Estimated cost of discounting

**Business Question:** Roughly how much revenue are we "giving away"
via discounts, in dollar terms, by year?

**SQL:** *(see source file — `sales / (1 - discount) - sales`)*

**Explanation — an honest methodological note:** the source data
doesn't include a separate "list price" field, so this backs into an
estimated full-price value from the discounted `sales` figure and the
`discount` rate. This is explicitly labeled as an **estimate** in the
query's own comments — presenting it as an exact reported figure
would overstate confidence the underlying data doesn't support.

**Output:**
| order_year | actual_revenue | estimated_revenue_given_up |
|---|---|---|
| 2011 | $2,259,451.64 | ~$462,342 |
| 2012 | $2,677,439.91 | ~$486,287 |
| 2013 | $3,405,748.03 | ~$622,151 |
| **2014** | $4,299,867.67 | **~$793,211** |

**Business Insight:** The estimated cost of discounting has grown
faster than revenue itself (revenue +90% from 2011–2014, estimated
discount cost +72% — actually slightly *slower*, which is a
reassuring detail finance should see spelled out rather than just
the raw dollar increase). Still, nearly **$793K in estimated foregone
revenue in 2014 alone** is a substantial number worth cross-referencing
against SALES-02's finding that discounts above 20% are actively
loss-making.

---

## FIN-05: Ship mode usage vs. order priority

**Business Question:** Are we using expedited shipping appropriately
— do Critical-priority orders actually use faster shipping modes?

**SQL:** *(see source file — window aggregate `SUM(COUNT(*)) OVER
(PARTITION BY order_priority)` used to compute a percentage within
each priority group)*

**Output:**
| order_priority | ship_mode | pct_within_priority |
|---|---|---|
| Critical | First Class | 44.10% |
| Critical | Second Class | 37.03% |
| Critical | Same Day | 18.87% |
| ... | ... | ... |
| **Low** | **Standard Class** | **100.00%** |

**Business Insight:** Unlike SALES-04 (which found priority has
almost no effect on *profit margin*), this shows priority has a
**perfect, clean relationship with shipping mode choice**: Critical
orders never use Standard Class (0%), and Low-priority orders use
*only* Standard Class (100%). This is a good, complementary pairing
for a stakeholder presentation — priority correctly drives
*logistics* decisions, just not profitability ones, and both
findings are worth showing side by side rather than in isolation.

---

## FIN-06: Quarterly profit margin trend

**Business Question:** Is our profit margin — not just revenue —
improving or eroding over time?

**SQL:** *(see source file — a finance-focused companion to EXEC-04's
revenue view)*

**Output (by year, showing range):**
| year | margin range across quarters |
|---|---|
| 2011 | 10.13% – 11.94% |
| 2012 | 10.43% – 13.05% |
| 2013 | 10.59% – 13.11% |
| 2014 | 10.88% – 12.50% |

**Business Insight:** Profit margin has stayed within a **fairly
narrow band (roughly 10–13%) for all 16 quarters** in the dataset —
there's no long-term erosion or expansion trend, despite revenue
nearly doubling over the same period. Combined with FIN-01's flat
AOV finding, the overall financial picture is one of **stable unit
economics at meaningfully larger scale** — a reassuring, not alarming,
story for finance, with the notable exception of the discount-driven
margin risk already flagged in SALES-02.
