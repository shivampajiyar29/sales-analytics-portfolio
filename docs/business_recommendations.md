# Business Recommendations

Every recommendation below traces back to a specific query in
[`docs/sql_analysis/`](sql_analysis/README.md) — nothing here is a
generic retail platitude. Priority reflects a combination of expected
dollar impact and how directly actionable the finding is; effort is a
rough analyst-level estimate of implementation complexity, not a
formal project estimate.

## Priority Summary

| # | Recommendation | Priority | Expected Impact | Effort | Owner |
|---|---|---|---|---|---|
| 1 | Cap discounts at 20% on standard orders | 🔴 High | ~$793K/yr recoverable | Low | VP Sales |
| 2 | Review Tables sub-category pricing/cost structure | 🔴 High | Eliminate ~$64K annual loss | Medium | VP Sales |
| 3 | Move top customers to margin-based (not revenue-based) tiering | 🔴 High | Prevents unprofitable "VIP" treatment | Low | Marketing |
| 4 | Investigate Technology loss-leaders (e.g. Cubify 3D Printer line) | 🟡 Medium | Product-specific, est. $8-9K/product | Medium | VP Sales / Product |
| 5 | Operational review of Southeast Asia region economics | 🟡 Medium | Margin recovery on $884K revenue base | High | Regional Manager (APAC) |
| 6 | Increase investment in EMEA (fastest-growing region) | 🟡 Medium | Compounding growth capture | Medium | Regional Manager (EMEA) |
| 7 | Plan Q4 inventory/staffing around confirmed seasonality | 🟡 Medium | Avoid stockouts on ~2x normal demand | Medium | Operations |
| 8 | Audit Same Day shipping pricing vs. cost | 🟢 Low | Cost-recovery verification | Low | Operations/Finance |
| 9 | Shift growth strategy toward acquisition, not upsell | 🟡 Medium | Strategic — reframes growth narrative | Low | Executive Team |
| 10 | Formal review of Canada market investment | 🟢 Low | 0.53% of revenue — clarify strategic intent | Low | Executive Team |

---

## Detail

### 1. Cap discounts at 20% on standard orders 🔴 High Priority

**Supporting query:** [SALES-02](sql_analysis/02_sales_queries.md#sales-02-discount-level-vs-profit-margin)

**Finding:** Profit margin declines monotonically as discount
increases, turning negative above 20% discount. The 30%+ discount
bracket alone — 10,361 line items, over 20% of all orders — runs a
**−51.27% margin** and accounts for a **$793,530 loss**, more than
half of total company profit.

**Recommendation:** Introduce a hard discount ceiling (e.g. 20-25%)
for standard sales workflows, with any exception requiring managerial
approval. This is a policy change, not a system rebuild — low effort,
highest expected impact of any finding in this project.

**Expected impact:** Recovering even half of the 30%+ bracket's
current loss would add roughly **$395K** back to annual profit — a
27% increase over current total profit ($1.47M).

---

### 2. Review Tables sub-category pricing/cost structure 🔴 High Priority

**Supporting queries:** [EXEC-05](sql_analysis/01_executive_queries.md#exec-05-best-and-worst-sub-categories-by-profit-margin), [SALES-01](sql_analysis/02_sales_queries.md#sales-01-sub-categories-with-a-negative-profit-margin)

**Finding:** Tables is the only sub-category in the entire business
losing money outright (−8.46% margin, −$64,083.55 total), and is very
likely the specific driver of Furniture's category-wide margin
weakness (6.5–7.5% vs. Technology's 13–14.5%).

**Recommendation:** A dedicated pricing and cost-of-goods review for
the Tables sub-category specifically — likely overlapping with
Recommendation #1, since heavy discounting is plausibly the direct
cause, but worth confirming rather than assuming.

**Expected impact:** Bringing Tables to break-even would recover the
full $64K loss; bringing it to the Furniture category average (6.5%)
would add roughly **$113K** in profit.

---

### 3. Move top customers to margin-based tiering 🔴 High Priority

**Supporting query:** [CUSTOMER-05](sql_analysis/04_customer_queries.md#customer-05-high-revenue-customers-with-disproportionately-low-profit)

**Finding:** Two customers in the top-20 by lifetime revenue (Sean
Miller, Becky Martin) are actually **unprofitable** (−1.16% and −4.04%
margin respectively). A naive revenue-based VIP program would
actively reward unprofitable accounts.

**Recommendation:** Marketing/account management should segment "high
value" by margin contribution, not gross revenue. This is a
definitional/process change — low implementation effort, but
high-value in preventing continued margin erosion on accounts
currently being treated as top-tier.

**Expected impact:** Prevents further erosion; a renegotiated
discount structure specifically for these accounts could plausibly
convert them from a combined ~−$1,500 loss to modest profitability.

---

### 4. Investigate Technology loss-leaders 🟡 Medium Priority

**Supporting query:** [SALES-06](sql_analysis/02_sales_queries.md#sales-06-loss-making-products-despite-high-sales-volume)

**Finding:** Even Technology — the company's strongest category —
contains individually loss-making products at meaningful volume (e.g.
the Cubify CubeX 3D Printer loses ~80% of its own sales value in
profit).

**Recommendation:** A product-level (not category-level) cost review
for the specific SKUs identified in SALES-06 — this is a different
root cause than discounting (SALES-02) and needs separate
investigation into cost-of-goods or list pricing.

---

### 5. Operational review of Southeast Asia region economics 🟡 Medium Priority

**Supporting query:** [REGIONAL-05](sql_analysis/03_regional_queries.md#regional-05-region-profit-margin-vs-company-wide-average)

**Finding:** Southeast Asia combines meaningful revenue ($884K) with
the weakest regional margin in the company (2.02% vs. 11.61% company
average) — a 9.59-point gap.

**Recommendation:** A regional-level review (pricing, shipping cost,
or discount practices specific to Southeast Asia) — flagged as higher
effort since it requires region-specific operational data this
project's dataset doesn't fully capture (e.g. local cost structures).

---

### 6. Increase investment in EMEA 🟡 Medium Priority

**Supporting query:** [REGIONAL-02](sql_analysis/03_regional_queries.md#regional-02-year-over-year-growth-by-region)

**Finding:** EMEA is the fastest-growing region in the company
(+47.42% YoY in the most recent year) despite being a relatively
small absolute market (6.38% of total revenue).

**Recommendation:** Consider allocating additional marketing/sales
resources to EMEA while growth momentum is strong — capturing
compounding growth is generally more efficient than trying to
re-accelerate a stalled region later.

---

### 7. Plan Q4 inventory/staffing around confirmed seasonality 🟡 Medium Priority

**Supporting queries:** [EXEC-04](sql_analysis/01_executive_queries.md#exec-04-quarterly-revenue-trend), [FIN-03](sql_analysis/05_operations_finance_queries.md#fin-03-monthly-revenue-trend-with-3-month-moving-average)

**Finding:** Q4 is the strongest quarter every single year in the
dataset, with the gap widening over time (Q4 2014 revenue nearly
double Q1 2014).

**Recommendation:** Formalize Q4 as a planned demand surge in
inventory and staffing planning, rather than treating each year's Q4
spike as a surprise.

---

### 8. Audit Same Day shipping pricing vs. cost 🟢 Low Priority

**Supporting query:** [SALES-03](sql_analysis/02_sales_queries.md#sales-03-sales-and-profitability-by-shipping-mode)

**Finding:** Same Day shipping cost is 17.38% of revenue on those
orders — more than double Standard Class (8.11%).

**Recommendation:** Confirm whether current Same Day pricing to
customers recovers this elevated cost, or whether speed is being
silently subsidized. Lower priority since the dollar exposure here is
much smaller than Recommendations #1–3.

---

### 9. Shift growth narrative toward acquisition, not upsell 🟡 Medium Priority (strategic)

**Supporting queries:** [FIN-01](sql_analysis/05_operations_finance_queries.md#fin-01-average-order-value-overall-and-by-year), [CUSTOMER-06](sql_analysis/04_customer_queries.md#customer-06-average-order-value-by-segment-and-year)

**Finding:** Average Order Value has stayed essentially flat (~$500)
across four years and all three segments, while revenue nearly
doubled entirely from order volume growth.

**Recommendation:** This is a strategic framing recommendation, not
an operational fix — leadership planning should explicitly account
for growth coming from customer/order acquisition, not per-order
spend increases, since assuming the latter would misallocate strategy
(e.g. over-investing in upsell tactics that haven't historically
moved the needle).

---

### 10. Formal review of Canada market investment 🟢 Low Priority

**Supporting query:** [EXEC-06](sql_analysis/01_executive_queries.md#exec-06-each-markets-contribution-to-total-revenue)

**Finding:** Canada contributes just 0.53% of total company revenue —
by far the smallest market.

**Recommendation:** Not necessarily "exit Canada" — but a deliberate
strategic decision (continued minimal presence vs. renewed investment
vs. wind-down) rather than passive continuation, since 0.53% suggests
it currently receives disproportionately little attention either way.
