# Page 5: Customer Analysis — Specification

## Business Summary

**Business Question:** Who are our most valuable customers, and does
"most valuable" mean the same thing as "highest revenue"?

**Key Findings:**
- **No.** Two customers in the top-20 by lifetime revenue — Sean
  Miller and Becky Martin — are actually **losing GlobalMart money**
  (−1.16% and −4.04% margin respectively). A revenue-only ranking
  would flag both as VIPs (CUSTOMER-05).
- The customer base is overwhelmingly loyal: **99.37% of customers
  are repeat buyers** (1,580 of 1,590) — so the real challenge here
  isn't retention, it's ensuring repeat relationships are actually
  profitable ones (CUSTOMER-02).
- Customer segment (Consumer/Corporate/Home Office) does **not**
  meaningfully predict profitability — margin varies by less than 0.5
  percentage points across all three segments (CUSTOMER-03 — see
  removal note below for why this doesn't get its own visual).

**Business Recommendation:** Marketing and account management should
tier customers by **margin contribution, not gross revenue**
(`business_recommendations.md`, Recommendation #3) — the Top 20 table
below is designed to make that distinction actionable, not just
visible.

---

**Wireframe:** [`page5_customer_analysis.svg`](../wireframes/page5_customer_analysis.svg) · **Mobile:** [`page5_customer_analysis_mobile.svg`](../wireframes/page5_customer_analysis_mobile.svg)

## Removed Visuals (categorized)

| Visual | Reason | Detail |
|---|---|---|
| CUSTOMER-03 (Segment performance) | **[Low actionability]** | Margin varies <0.5pt across segments — the same category of null finding already cut as SALES-04 on Page 2, applied consistently |
| CUSTOMER-04 (Purchase frequency distribution) | **[Low actionability]** | Descriptive context only; doesn't change a stakeholder's next action. The loyalty framing this page needs is carried by the compact Repeat Rate stat instead |
| CUSTOMER-06 (AOV by segment/year) | **[Duplicate insight, deferred]** | Belongs company-wide on Page 7 (KPI Tracking); showing it split by segment here would just restate CUSTOMER-03's already-cut finding a second way |
| CUSTOMER-02 (Repeat Rate) | *Not removed* — demoted from a full gauge visual to a compact KPI card | Real and necessary context for interpreting the hero finding, but doesn't need a full visual's worth of page space |

## 1. Layout

Compact repeat-rate stat in the header band (context, not a hero).
Full-width scatter plot as the hero visual. Full-width actionable
table below it — the two visuals work as a pair: the scatter shows
the *pattern* exists across the whole customer base, the table gives
marketing the *exact names* to act on.

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| Repeat Rate stat | Compact Card (small, header-band placement) | `[Repeat Customer Rate %]` | CUSTOMER-02 |
| Customer Revenue vs. Margin (hero) | Scatter plot, one dot per customer | X: `[Total Revenue]`; Y: `[Profit Margin %]`; Details: `customers[customer_name]` | CUSTOMER-05 |
| Top 20 Customers, redesigned | Table with Top N=1-20 filter | `customers[customer_name]`, `customers[segment]`, `[Total Revenue]`, `[Profit Margin %]` | CUSTOMER-01, merged with the margin awareness from CUSTOMER-05 |

**No new measures required.** All three visuals reuse
`[Total Revenue]`, `[Profit Margin %]`, and
`[Repeat Customer Rate %]` — all already validated in Step 8. This is
the second consecutive page (after Page 4) needing zero new DAX,
which is itself worth noting: the 12-measure core library built in
Step 8 is proving genuinely sufficient for most of the dashboard,
not just the pages it was originally designed against.

## 3. DAX Behind Each Visual

- Repeat Rate stat: `[Repeat Customer Rate %]` — existing.
- Scatter: `[Total Revenue]`, `[Profit Margin %]` — existing (same
  two measures driving Page 4's scatter, now at customer grain
  instead of sub-category grain).
- Table: `[Total Revenue]`, `[Profit Margin %]`, plus a **Top N = 20**
  visual-level filter on `customers[customer_name]` by
  `[Total Revenue]` — the same built-in Power BI feature used for
  Page 3's Top Customer per Region table, reused rather than
  reinvented.

## 4. Interactions & Drill-Through

- Standard Filter cross-filtering between the Segment slicer and both
  visuals.
- **This page is a drill-through *destination*, not a source** — both
  Page 1 (sub-category bar chart, drilling to Product Analysis) and
  Page 3 (Top Customer per Region table, drilling to **this page**)
  already established their drill-through paths. No further
  drill-through is added *from* this page, keeping the dashboard's
  total drill-through count at 2, per the discipline established on
  Pages 3–4.

## 5. Conditional Formatting

- Scatter plot: red (`#C62828`) for any customer with negative
  margin, blue (`#4C72B0`, the neutral primary color — not green) for
  everyone else. **Deliberately not green for positive-margin
  customers**: with 1,588 of 1,590 customers profitable, coloring all
  of them green would be visual noise, not signal — red is reserved
  for the genuinely small, actionable minority.
- Table: `[Profit Margin %]` column uses the same red/blue rule as
  the scatter (not red/green) for visual consistency between the two
  paired visuals on this page.

## 6. Tooltip Design

- Repeat Rate stat: no tooltip needed (a single compact number).
- Scatter: default tooltip (customer name, revenue, margin) — sufficient, no custom page needed, consistent with the lean approach on Pages 3–4.
- Table: no additional tooltip needed — a table's cells are already the full information.

## 7. Mobile Layout

Both the hero scatter and the Top 20 table are kept — the repeat-rate
stat stays in a compact header position. Nothing is dropped on this
page's mobile layout: unlike Page 1's 7-slice donut or Page 3's
multi-level matrix, neither the scatter nor the table has a specific
mobile-rendering problem, and both are essential to the page's single
core message.

## 8. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| Repeat Rate stat | 99.37% | CUSTOMER-02 | ☐ |
| Scatter, Sean Miller | Revenue $35,170.97, Margin −1.16%, shown in red | CUSTOMER-05 | ☐ |
| Scatter, Becky Martin | Revenue ~$27,170.01, Margin −4.04%, shown in red | CUSTOMER-05 | ☐ |
| Table, #1 by revenue | Tom Ashbrook, $40,488.09 | CUSTOMER-01 | ☐ |
| Table, Sean Miller's row | Margin % column shows −1.16% in red | Cross-check against CUSTOMER-05 | ☐ |
| Table row count | Exactly 20 | Top N filter configuration | ☐ |
