# Page 2: Sales Analysis — Specification

## Business Summary

**Business Question:** Which products, discounts, and shipping
choices most influence sales performance?

**Key Findings:**
- Higher discounts increase order volume but reduce profitability
  beyond an optimal threshold — margin turns negative above 20%
  discount, and the 30%+ bracket runs a −51.27% margin (SALES-02).
- Ship mode is primarily a cost/logistics lever, not a revenue
  driver — Standard Class carries the most revenue simply because
  it's the most-used mode, while shipping *cost* as a share of
  revenue varies far more by mode (8.11% Standard vs. 17.38% Same
  Day, SALES-03) than mode varies revenue itself. Product mix
  (Technology vs. Furniture vs. Office Supplies, EXEC-03) is the
  larger driver of revenue differences.
- Top products generate a disproportionate share of revenue: **the
  top 10% of products (378 of 3,788) account for 50.73% of total
  revenue** (verified directly against the database — not an
  assumed Pareto split) — this concentration is exactly why the
  Top/Bottom Products table below matters for inventory focus.

**Business Recommendation:** Maintain discounts within the profitable
range (below ~20%), prioritize inventory and promotional focus on the
top-decile products driving half of all revenue, and treat deep
discounting as a lever to use sparingly rather than a default sales
tactic. This aligns with `business_recommendations.md`,
Recommendations #1 and #4.

---

**Wireframe:** [`page2_sales_analysis.svg`](../wireframes/page2_sales_analysis.svg) · **Mobile:** [`page2_sales_analysis_mobile.svg`](../wireframes/page2_sales_analysis_mobile.svg)

**Design note:** kept deliberately leaner than Page 1 — 4 visuals,
not 6, and no new one-off measures beyond what's already in
`measure_catalog.md`. The Order Priority chart (SALES-04) is cut from
this page entirely: Step 6 found priority has almost no effect on
margin, and a null finding doesn't earn space on a page built to
drive action. It's still fully documented in
`sql_analysis/02_sales_queries.md` for anyone who wants it.

## 1. Layout

Hero visual on top (discount vs. margin, full width, largest) — the
one chart a viewer should understand even if they look at nothing
else on the page. Three smaller supporting visuals below it, each
answering a natural follow-up question a stakeholder would ask after
seeing the hero chart.

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| Discount vs. Margin (hero) | Clustered column ($ revenue) + line (% margin), bookmark-toggled | X: `orders[discount_bracket]`; Column Y: `[Total Revenue]`; Line Y: `[Profit Margin %]` | SALES-02 |
| Negative-Margin Sub-Categories | Horizontal bar, red only (all bars here are losses by definition) | Y: `products[sub_category]`; X: `[Total Profit]`, filtered to `[Total Profit] < 0` | SALES-01 |
| Shipping Cost % by Ship Mode | Horizontal bar | Y: `orders[ship_mode]`; X: a new measure, `Shipping Cost % of Revenue = DIVIDE(SUM(orders[shipping_cost]), [Total Revenue])` | SALES-03 |
| Top & Bottom Products | Table, with a slicer/toggle for "Most Profitable" vs. "Least Profitable" | `products[product_name]`, `[Total Profit]`, sorted descending or ascending | SALES-05, SALES-06 |

**One new measure required:** `Shipping Cost % of Revenue` — this is
the only genuinely new DAX on this page, and it directly mirrors
`kpi_dictionary.md`'s existing "Shipping Cost as % of Revenue" KPI
formula, just expressed as a measure rather than only a SQL query.

## 3. DAX Behind Each Visual

- Hero chart: `[Total Revenue]`, `[Profit Margin %]` — both already validated (Step 8)
- Negative-margin chart: `[Total Profit]` — already validated
- Shipping chart: new `Shipping Cost % of Revenue` measure (see above)
- Products table: `[Total Profit]` — already validated

## 4. Interactions & Drill-Through

- Standard slicer/cross-filter behavior (Filter, Power BI default) —
  no overrides needed on this page, unlike Page 1's donut/combo
  highlight override. There's no equivalent "preserve total context"
  need here, since none of these 4 visuals share Page 1's specific
  shape problem.
- **Bookmark toggle** on the hero chart: two bookmarks ("$ View,"
  "% View") each showing/hiding the column vs. line series, letting
  Finance (who wants dollar amounts) and Sales (who wants percentage
  margin) both get their preferred framing without needing two
  separate pages.
- No drill-through configured on this page — the Top/Bottom Products
  table is already the most granular view this data supports; a
  further "drill into one product" page isn't a real business need
  identified in `dashboard_requirements.md`, so one wasn't invented.

## 5. Conditional Formatting

- Hero chart bars: green (`#2E7D32`) for >=0% margin brackets, red
  (`#C62828`) for negative — identical rule to Page 1, applied
  consistently.
- Negative-Margin chart: every bar is red by definition (the visual
  is pre-filtered to losses only) — no conditional rule needed, just
  a fixed red fill.
- Top/Bottom Products table: `[Total Profit]` column uses a
  background data bar, split green/red at zero — makes the "Cubify
  3D Printer is a loss-maker" finding visible at a glance in a table
  row, not just readable as a number.

## 6. Tooltip Design

Kept simple, per this page's leaner brief: default tooltips showing
the underlying measure value and its category label are sufficient
for all 4 visuals — no custom tooltip pages needed here (unlike Page
1's sub-category chart, which specifically benefited from richer
context before a drill-through decision; nothing on this page drives
a comparable decision point).

## 7. Mobile Layout

Per the mobile wireframe: only the **hero chart** and
**Negative-Margin Sub-Categories** chart are kept. Shipping Cost and
the Top/Bottom Products table are dropped — the single most important
business message on this page (discounting is destroying margin) is
fully conveyed by the two kept visuals; forcing a wide table onto a
360px screen would produce an unreadable result for no real gain in
understanding.

## 8. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| Hero chart, No Discount bracket | +25.32% margin | SALES-02 | ☐ |
| Hero chart, 30%+ bracket | −51.27% margin, shown in red | SALES-02 | ☐ |
| Negative-Margin chart | Exactly 1 bar: Tables, −$64,083.55 | SALES-01 | ☐ |
| Shipping chart, Same Day | 17.38% | SALES-03 | ☐ |
| Shipping chart, Standard Class | 8.11% (lowest) | SALES-03 | ☐ |
| Products table, Most Profitable, #1 | Canon imageCLASS 2200, $25,199.94 | SALES-05 | ☐ |
| Products table, Least Profitable, #1 | Cubify CubeX 3D Printer, −$8,879.97 | SALES-06 | ☐ |
| Bookmark toggle | Switching "$ View" <-> "% View" changes only which series is visible on the hero chart, not the underlying data | Manual click-test | ☐ |
