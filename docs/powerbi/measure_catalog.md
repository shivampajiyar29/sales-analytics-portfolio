# DAX Measure Catalog

Every planned DAX measure for this project, in one place — the Power
BI-specific counterpart to
[`docs/sql_analysis/query_catalog.md`](../sql_analysis/query_catalog.md).
This is a **living document**: the "Status" column is updated as each
measure is actually built and validated across Step 8's Parts 2
(base measures) and 3 (derived measures).

**Status legend:** 📋 Planned · 📝 Spec Finalized (DAX written, ready
to build — see linked guide) · 🔨 Built (unvalidated) · ✅ Validated
(confirmed against `docs/dax_validation.md` in a real Power BI
Desktop build)

## Base Measures

DAX finalized in [`powerbi/dax/base_measures.dax`](../../powerbi/dax/base_measures.dax) — build/validate via [Step 8 Part 2 guide](step8_part2_base_measures_guide.md).

| Measure | DAX | Format String | Display Folder | Status |
|---|---|---|---|---|
| `Total Revenue` | `SUM(orders[sales])` | `$#,##0.00` | Revenue | 📝 Spec Finalized |
| `Total Profit` | `SUM(orders[profit])` | `$#,##0.00` | Profitability | 📝 Spec Finalized |
| `Distinct Order Count` | `DISTINCTCOUNT(orders[order_id])` | `#,##0` | Volume | 📝 Spec Finalized |
| `Total Customers` | `DISTINCTCOUNT(customers[customer_id])` | `#,##0` | Customer | 📝 Spec Finalized |
| `Estimated Discount Cost` | `SUMX(FILTER(orders, orders[discount] > 0), orders[sales]/(1-orders[discount]) - orders[sales])` | `$#,##0.00` | Profitability | 📝 Spec Finalized |

## Derived Measures

DAX finalized in [`powerbi/dax/derived_measures.dax`](../../powerbi/dax/derived_measures.dax) — build/validate via [Step 8 Part 3 guide](step8_part3_derived_measures_guide.md).

| Measure | DAX | Format String | Display Folder | Depends On | Status |
|---|---|---|---|---|---|
| `Profit Margin %` | `DIVIDE([Total Profit], [Total Revenue])` | `0.00%` | Profitability | `Total Profit`, `Total Revenue` | 📝 Spec Finalized |
| `Average Order Value` | `DIVIDE([Total Revenue], [Distinct Order Count])` | `$#,##0.00` | Revenue | `Total Revenue`, `Distinct Order Count` | 📝 Spec Finalized |
| `Prior Year Revenue` | `CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('DateTable'[Date]))` | `$#,##0.00` | Revenue \ Time Intelligence | `Total Revenue` | 📝 Spec Finalized |
| `YoY Revenue Growth %` | `DIVIDE([Total Revenue] - [Prior Year Revenue], [Prior Year Revenue])` | `0.00%;-0.00%` | Revenue \ Time Intelligence | `Total Revenue`, `Prior Year Revenue` | 📝 Spec Finalized |
| `Repeat Customers` | `COUNTROWS(FILTER(VALUES(customers[customer_id]), CALCULATE(DISTINCTCOUNT(orders[order_id])) > 1))` | `#,##0` | Customer | — (base measure using `FILTER`) | 📝 Spec Finalized |
| `Orders per Customer` | `DIVIDE([Distinct Order Count], [Total Customers])` | `0.00` | Customer | `Distinct Order Count`, `Total Customers` | 📝 Spec Finalized |
| `Repeat Customer Rate %` | `DIVIDE([Repeat Customers], [Total Customers])` | `0.00%` | Customer | `Repeat Customers`, `Total Customers` | 📝 Spec Finalized |

## Dynamic Title Measures (text measures, not numeric)

| Measure | DAX | Used On | Status |
|---|---|---|---|
| `Executive Summary Title` | `"Revenue: " & FORMAT([Total Revenue], "$#,##0") & " | Margin: " & FORMAT([Profit Margin %], "0.0%")` | Page 1 title | 📝 Spec Finalized — see `pages/page1_executive_summary.md` |
| `Sales Analysis Title` | `"Discount Cost (Est.): " & FORMAT([Estimated Discount Cost], "$#,##0")` | Page 2 title | 📝 Spec Finalized — see `pages/page2_sales_analysis.md` |

## Supporting Measures (page-specific, non-KPI)

| Measure | DAX | Used On | Status |
|---|---|---|---|
| `Shipping Cost % of Revenue` | `DIVIDE(SUM(orders[shipping_cost]), [Total Revenue])` | Page 2, Shipping Cost chart | 📝 Spec Finalized — see `pages/page2_sales_analysis.md` |
| `Company Avg Margin` | `CALCULATE([Profit Margin %], ALL(regions))` | Page 3, Region Margin reference line | 📝 Spec Finalized — see `pages/page3_regional_analysis.md` |
| `Moving Avg Revenue (3M)` | `AVERAGEX(DATESINPERIOD('DateTable'[Date], LASTDATE('DateTable'[Date]), -3, MONTH), [Total Revenue])` | Page 6, Forecast hero chart | 📝 Spec Finalized — see `pages/page6_forecasting.md` |

## Tooltip-Specific Measures

| Measure | DAX | Used On | Status |
|---|---|---|---|
| `Market % of Total` | `DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(regions[market])))` | Page 1, Market donut tooltip | 📝 Spec Finalized — see `pages/page1_executive_summary.md` |

## Display Folder Organization

Measures are grouped into display folders (Revenue, Profitability,
Volume, Customer, and time-intelligence sub-folders) so the Fields
pane in Power BI Desktop doesn't become a single unsorted list of 12+
measures — a real usability concern once a model grows past a
handful of measures, and a detail worth explicitly organizing rather
than leaving to default alphabetical order.

## Naming Convention

- Measure names use **Title Case with spaces** (`Total Revenue`, not
  `total_revenue` or `TotalRevenue`) — this is the Power BI/DAX
  community convention, distinct from the `snake_case` used for
  PostgreSQL columns (Step 4) and Python variables (Step 7).
  Deliberately different conventions per tool, each following that
  tool's own ecosystem norm, rather than forcing one style
  everywhere.
- Percentage measures are suffixed `%` in the name itself
  (`Profit Margin %`), so its unit is unambiguous even before
  checking the format string.

## How This Catalog Is Used

1. **Part 2** builds and validates the 5 Base Measures — status
   updates to 🔨 then ✅ as each is built and checked against
   `docs/dax_validation.md`.
2. **Part 3** builds and validates the 7 Derived Measures + 2 dynamic
   title measures the same way.
3. **Step 9** (dashboard pages) references this catalog directly —
   no page should introduce a new ad-hoc measure not listed here
   without first adding it to this catalog, keeping the measure list
   and the dashboard's actual needs in sync.
