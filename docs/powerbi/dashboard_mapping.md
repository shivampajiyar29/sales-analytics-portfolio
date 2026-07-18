# Dashboard Mapping — SQL Query → Power BI Visual

Every one of the 30 queries from Step 6 is mapped here to a specific
Power BI page, visual type, and interaction behavior. This is the
build plan for Steps 8–9 — by the time dashboard construction starts,
every visual already has a validated query and a known-correct answer
behind it (from `docs/sql_analysis/`), so building the dashboard
becomes a visualization exercise, not a "what should this chart even
show" exercise.

Note: Power BI will use **DAX measures** operating on the imported
data model (Step 8), not these literal SQL queries — but each DAX
measure is designed to reproduce the exact same logic and, ideally,
the exact same numbers as its mapped SQL query. Cross-checking a DAX
measure's output against its SQL counterpart is a planned validation
step in Step 8, not an afterthought.

---

## Page 1: Executive Summary

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| EXEC-01 | 4 KPI cards (Revenue, Profit, Margin %, AOV) | — | Dynamic title showing selected date range |
| EXEC-02 | Line + column combo chart | X: order_year, Y: revenue (column) + YoY growth % (line, secondary axis) | Tooltip shows prior-year value |
| EXEC-06 | Donut chart | Market, % of total revenue | Click-to-cross-filter the whole page |
| EXEC-05 | Horizontal bar chart, diverging color (green/red) | sub_category, profit_margin_pct | Drill-through to Page 4 (Product Analysis) |

## Page 2: Sales Analysis

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| SALES-01 | Bar chart, red highlight for negative bars | sub_category, profit | Tooltip: revenue, margin % |
| SALES-02 | Clustered column (revenue) + line (margin %) combo | discount_bracket | **Bookmark**: toggle between $ and % view |
| SALES-03 | Clustered bar chart | ship_mode, shipping_cost_pct_of_revenue | Slicer: ship_mode |
| SALES-04 | Clustered column | order_priority, profit_margin_pct, avg_discount | Sorted by business logic order (Critical→Low), not alphabetical |
| SALES-05 | Table with data bars | product_name, category, total_profit | Drill-through to product detail page |
| SALES-06 | Table, conditional formatting (red for negative profit) | product_name, total_sales, total_profit | Tooltip explains "high volume, losing money" |

## Page 3: Regional Analysis

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| REGIONAL-01 | Matrix (Market → Region hierarchy) | market, region, revenue, rank | Expand/collapse hierarchy |
| — (derived) | Filled map | country, sales (color intensity) | Click country → cross-filters page |
| REGIONAL-02 | Bar chart, color scale by growth rate | region, yoy_growth_pct | Slicer: year |
| REGIONAL-03 | Table | region, top customer, revenue | Drill-through to Page 5 (Customer Analysis) |
| REGIONAL-04 | Bar chart, top 10 | city, revenue | Tooltip: order_count |
| REGIONAL-05 | Bar chart with reference line at company average | region, region_margin_pct | Reference line = 11.61% (EXEC-01 value) |
| REGIONAL-06 | 100% stacked bar chart, one bar per market | market, region, pct_of_market | Slicer: market |
| FIN-02 | Bar chart | market, shipping_pct_of_revenue | Secondary metric: avg_shipping_cost_per_order (tooltip) |

## Page 4: Product Analysis

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| EXEC-03 | Stacked column, one series per category | order_year, category, revenue | Slicer: category |
| EXEC-05 | Bar chart (already used Page 1 — repeated here filtered to Product context) | sub_category, profit_margin_pct | Synced slicers with Page 1 |
| — (derived) | Treemap | category → sub_category → product_name, sized by revenue | Click to drill into sub-category |
| SALES-06 | Table (repeated, product-focused framing) | product_name, total_sales, total_profit | — |

## Page 5: Customer Analysis

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| CUSTOMER-01 | Table with data bars, top 20 | customer_name, segment, lifetime_value | Drill-through target from REGIONAL-03 |
| CUSTOMER-02 | Gauge/donut chart | repeat vs. one-time %, value = 99.37% | Dynamic title: "Repeat Rate: 99.37%" |
| CUSTOMER-03 | Clustered column | segment, revenue, profit_margin_pct, AOV | Slicer: segment |
| CUSTOMER-04 | Bar chart (histogram-style) | frequency_bucket, customer_count | — |
| CUSTOMER-05 | **Scatter plot** — revenue (X) vs. margin % (Y), one dot per customer | customer_name, revenue, margin_pct | Quadrant reference lines at company-avg revenue and 0% margin; the "high revenue, negative margin" quadrant is the whole point of this visual |
| CUSTOMER-06 | Line chart, one line per segment | order_year, segment, avg_order_value | Shows the "flat AOV" finding visually |

## Page 6: Forecasting

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| FIN-03 | Line chart with Power BI's built-in **Forecast** analytics feature | month_start, revenue, moving_avg_3mo | Forecast line projects 3 months forward with confidence interval |
| EXEC-02 | Line chart | order_year, revenue | Trend line overlay |
| EXEC-04 | Column chart | quarter_start, revenue | Highlights recurring Q4 seasonality visually |

## Page 7: KPI Tracking

| Query | Visual | Fields | Interaction |
|---|---|---|---|
| EXEC-01 | KPI cards with sparklines | revenue, profit, margin %, AOV, order_count | Updates live with page-level slicers |
| FIN-01 | Line chart with flat reference band | order_year, avg_order_value | Shows AOV stability finding |
| FIN-06 | Line chart | quarter_start, profit_margin_pct | Reference band: 10–13% (the stable range found in Step 6) |
| CUSTOMER-02 | Gauge | repeat rate % | Target line at an assumed 90% (illustrative goal-setting) |
| FIN-04 | Column chart | order_year, estimated_revenue_given_up | Labeled clearly as an estimate (per Step 6's disclosed methodology) |

---

## Cross-Page Interaction Features (planned for Steps 8–9)

- **Drill-through paths:** Page 1 (sub-category bar) → Page 4 (Product
  Analysis); Page 3 (region top customer table) → Page 5 (Customer
  Analysis) — chosen because these are the two places in the SQL
  analysis where one stakeholder's question naturally leads to
  another's (a regional manager asking "who is this customer" is a
  real, common follow-up).
- **Bookmarks:** SALES-02's discount view toggles between an
  absolute-dollar view and a percentage-margin view — because both
  framings matter for different audiences (Finance wants $, Sales
  wants %).
- **Dynamic titles:** built on the DAX pattern
  `"Revenue: " & FORMAT([Total Revenue], "$#,##0")` so titles update
  as slicers change, rather than displaying a static label that
  disagrees with the filtered data underneath it.
- **Synced slicers:** category/sub-category selections stay
  consistent between Page 1 and Page 4, so a user drilling from the
  executive view into product detail doesn't lose their filter
  context.

---

## Python EDA Prototypes (Step 7)

The following charts have already been prototyped in Python
(`python/scripts/eda_visualizations.py`) as a proof-of-concept for
their Power BI counterparts above, and are viewable directly at
`data/exports/charts/`:

- `executive_quarterly_revenue_trend.png` → prototype for the EXEC-04 visual (Page 1/6)
- `sales_discount_bracket_vs_margin.png` → prototype for SALES-02 (Page 2)
- `customer_revenue_vs_margin_scatter.html` → prototype for CUSTOMER-05 (Page 5) — interactive, matches the exact quadrant framing planned for the Power BI scatter plot
- `product_category_revenue_by_year.html` → prototype for EXEC-03 (Page 4)

Cross-referencing a Python prototype against its planned Power BI
visual is a deliberate validation step: if the Python chart shows a
pattern that the Power BI visual (built later, independently, on the
DAX model) doesn't reproduce, that's a signal to investigate the DAX
measure — not just the initial finding.
