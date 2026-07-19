# Page 3: Regional Analysis — Specification

## Business Summary

**Business Question:** Which regions are driving growth and
profitability, and where should regional investment or intervention
be focused?

**Key Findings:**
- EMEA is the fastest-growing region in the company (+47.42% YoY),
  despite being a relatively small market (6.38% of total revenue,
  per `EXEC-06`) — a growth opportunity that's easy to overlook if
  leadership only looks at absolute revenue size (REGIONAL-02).
- Southeast Asia combines meaningful revenue ($884K) with the
  **weakest regional margin in the company (2.02% vs. 11.61%
  company average** — a 9.59-point gap) — high revenue and weak
  margin together are a specific, actionable red flag, not just an
  underperforming region in general (REGIONAL-05).
- EU is the most geographically concentrated market — EU-Central
  alone generates $1.72M, nearly 3x either other EU region — while
  APAC and LATAM are more evenly distributed. This scale context
  matters for correctly interpreting growth rates: a region growing
  fast on a small base is a different opportunity than one growing
  fast on an already-large base (REGIONAL-01).

**Business Recommendation:** Increase investment in EMEA while its
growth momentum is strong, and open an operational review into
Southeast Asia's margin economics rather than treating it as simply
"underperforming." This aligns with `business_recommendations.md`,
Recommendations #5 and #6.

---

**Wireframe:** [`page3_regional_analysis.svg`](../wireframes/page3_regional_analysis.svg) · **Mobile:** [`page3_regional_analysis_mobile.svg`](../wireframes/page3_regional_analysis_mobile.svg)

**Design note:** 4 visuals, matching Page 2's discipline. Cut from
the original 7-visual plan in `dashboard_mapping.md`: a filled map
(redundant with the matrix below — both show revenue by geography,
and the matrix is more precise), the top-10-cities chart, the
region-share-of-market chart, and the shipping-cost-by-market chart.
None of the four cut visuals trace to a specific recommendation in
`business_recommendations.md` — they're interesting, but this page
isn't a "show everything we queried" page.

## 1. Layout

Hero visual on top (Region YoY Growth, full width) — the single
number leadership is most likely to act on (where to invest next).
Two visuals below providing the scale/margin context needed to
interpret that growth number correctly, plus one action-oriented
table.

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| Region YoY Growth (hero) | Bar chart, color-scaled by growth rate | Y: `regions[region]`; X: `[YoY Revenue Growth %]` | REGIONAL-02 |
| Revenue by Market > Region | Matrix (expandable hierarchy) | Rows: `regions[market]` > `regions[region]`; Values: `[Total Revenue]` | REGIONAL-01 |
| Region Margin vs. Company Average | Bar chart with a constant reference line | Y: `regions[region]`; X: `[Profit Margin %]`; reference line: `[Company Avg Margin]` (new) | REGIONAL-05 |
| Top Customer per Region | Table (Region grouping, Top N=1 filter on Customer) | `regions[region]`, `customers[customer_name]`, `[Total Revenue]` | REGIONAL-03 |

**One new measure required:**

```dax
Company Avg Margin = CALCULATE([Profit Margin %], ALL(regions))
```

This exists solely to draw the reference line on the third chart — it
recomputes `[Profit Margin %]` with the region filter removed
(`ALL(regions)`), so every bar can be compared against the
*unfiltered* 11.61% company figure even while each bar itself is
filtered to one region. This is the same `ALL()` pattern already used
in Page 1's `Market % of Total` measure — reused technique, not a new
one.

**No new measure needed for the Top Customer table**, despite it
looking like it should require a `RANKX()` formula. Power BI's
built-in **Top N visual-level filter** (Filters pane -> drag
`customer_name` in -> Filter type: Top N -> 1, by `[Total Revenue]`)
evaluates "top 1" **within each region group** automatically when the
table/matrix is grouped by region — no custom DAX ranking logic is
needed. Worth knowing the difference: reach for a Top N filter when a
built-in feature does the job; reach for `RANKX()` only when the
built-in filter genuinely can't express what's needed.

## 3. DAX Behind Each Visual

- Hero chart: `[YoY Revenue Growth %]` — the **exact same measure**
  from Page 1, now sliced by region instead of company-wide. This
  works correctly with no changes because `CALCULATE(...,
  SAMEPERIODLASTYEAR(...))` only modifies the date filter, leaving
  whatever region filter the visual applies untouched — a clean
  illustration of `model_best_practices.md`'s "one model, reused
  across all pages" principle actually paying off.
- Matrix: `[Total Revenue]` — already validated.
- Margin chart: `[Profit Margin %]` (already validated) + new
  `Company Avg Margin` for the reference line.
- Top Customer table: `[Total Revenue]` — already validated, used
  only to drive the Top N filter and as the displayed value.

## 4. Interactions & Drill-Through

- Standard Filter cross-filtering (Power BI default) between the
  slicers and all 4 visuals — no Highlight overrides needed here, for
  the same reason Page 2 didn't need any: none of these 4 visuals
  share Page 1's "preserve total context while showing a slice"
  requirement.
- **Drill-through:** right-clicking a row in the Top Customer table ->
  "Drill through -> Customer Analysis" navigates to Page 5, carrying
  the selected `customer_name` as a filter — this was already planned
  in `dashboard_mapping.md` and remains one of only two drill-through
  paths in the entire 7-page dashboard (the other being Page 1's
  sub-category -> Product Analysis), kept deliberately rare so each
  one is meaningful rather than every table having one by default.

## 5. Conditional Formatting

- Hero chart: color scale (not a fixed red/green split) from
  `#C62828` (slowest growth) through `#DD8452` to `#2E7D32` (fastest
  growth) — a **gradient**, not binary, since every region in this
  dataset is growing (no region is shrinking, per Step 6's finding),
  so a strict red/green split would misleadingly imply some regions
  are in decline when the real story is "everyone's growing, just at
  different rates."
- Margin chart: standard binary green/red split at the 11.61%
  reference line (not at zero) — a region below the *company average*
  is the meaningful threshold here, not a region with negative margin
  (none are negative), which is a deliberately different threshold
  logic than Page 2's discount chart used.

## 6. Tooltip Design

Default tooltips throughout — consistent with Page 2's lean brief.
The Top Customer table's tooltip additionally shows `customers[segment]`
(Consumer/Corporate/Home Office), giving useful context for the
drill-through decision without needing a full custom tooltip page.

## 7. Mobile Layout

Only the **hero growth chart** and **margin-vs-average chart** are
kept — the two visuals directly tied to this page's two
recommendations. The revenue matrix and top-customer table are
dropped: a multi-level matrix hierarchy is one of the hardest visual
types to use well on a phone screen, and the table's value is mostly
in its drill-through action, which remains available from the
desktop/tablet experience.

## 8. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| Hero chart, EMEA | +47.42% (fastest) | REGIONAL-02 | ☐ |
| Hero chart, Caribbean | +8.09% (slowest) | REGIONAL-02 | ☐ |
| Matrix, EU > Central | $1,720,554.00 | REGIONAL-01 | ☐ |
| Margin chart, Southeast Asia | 2.02%, shown in red (below 11.61% line) | REGIONAL-05 | ☐ |
| Margin chart, Canada | 26.62%, shown in green (highest) | REGIONAL-05 | ☐ |
| Reference line position | Exactly 11.61%, matching `[Profit Margin %]` unfiltered | REGIONAL-05 / EXEC-01 | ☐ |
| Top Customer table, Central region | Tamara Chand, $27,347.31 | REGIONAL-03 | ☐ |
| Drill-through from Top Customer table | Navigates to Customer Analysis, pre-filtered to that customer | Manual click-test | ☐ |
