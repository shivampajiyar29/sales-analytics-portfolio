# Page 1 Validation — Full Test Record

Extends the value checklist already in
[`page1_executive_summary.md`](pages/page1_executive_summary.md#8-validation-checklist)
with two additional validation dimensions that a static value check
doesn't cover: **interactive behavior** (does the page actually
respond correctly to clicks/slicers) and **tooltip logic consistency**
(do tooltips reuse validated measures, or silently recalculate their
own). This document exists specifically because of a real review
question worth taking seriously: a correct value shown once, on an
unfiltered page, doesn't prove the page behaves correctly once a
user starts interacting with it.

## Section A: Static Value Validation

Already fully specified in `pages/page1_executive_summary.md`,
Section 8 (11 rows: 4 KPI cards, YoY chart values including the 2011
blank case, donut slices, bar chart values, drill-through
navigation). Not repeated here — that checklist must pass before
Section B below is meaningful.

## Section B: Dynamic / Interactive Behavior Validation

| # | Test | Expected Result | Confirmed? |
|---|---|---|---|
| B1 | Select Year = 2013 in the Year slicer | `Executive Summary Title` updates to show 2013's revenue ($3,405,748.03) and margin, **not** the company-wide figures | ☐ |
| B2 | With no slicers applied, left-click the APAC slice of the Market donut | `Executive Summary Title` updates to reflect APAC-only revenue/margin — confirms the title responds to **cross-filter clicks**, not only slicer selections (see `page1_interactions.md`) | ☐ |
| B3 | Click the APAC donut slice | YoY combo chart bars stay **full height** (total company revenue per year) with the APAC portion **shaded/highlighted** within each bar — confirms the Highlight override (not Filter) was applied correctly per `page1_interactions.md` | ☐ |
| B4 | Click the APAC donut slice | Sub-category bar chart **re-filters** (not highlights) to show only APAC's sub-category margins — confirms Filter (not Highlight) was applied here, correctly different from B3 | ☐ |
| B5 | Click the "Tables" bar in the sub-category chart | KPI cards update to reflect Tables-only figures | ☐ |
| B6 | Right-click the "Tables" bar → Drill through → Product Analysis | Navigates to Page 4, pre-filtered to `sub_category = "Tables"` | ☐ |
| B7 | After B6, use the drill-through page's back arrow | Returns to Page 1 with the **original** (unfiltered, or however it was before B6) filter state intact — confirms drill-through doesn't corrupt the source page's state | ☐ |
| B8 | Clear all slicers/cross-filters (Home → Reset) | Page returns exactly to its default unfiltered view (Section A's values) — confirms no filter gets "stuck" | ☐ |
| B9 | Select Year = 2011 specifically | YoY combo chart's 2011 point shows no growth line/value (blank), and hovering it shows the tooltip's `YoY Revenue Growth %` field as blank/N/A rather than 0% or an error | ☐ |

## Section C: Tooltip Logic Consistency Validation

The specific concern this section addresses: does every tooltip
value trace back to an already-validated measure, or does any tooltip
contain a new, separately-computed formula that could silently drift
out of sync with the "real" measure over time?

| Tooltip | Fields Shown | DAX Reused From | New Formula Introduced? | Confirmed? |
|---|---|---|---|---|
| KPI Cards (sparkline) | `Total Revenue` trend | Existing `Total Revenue` measure, no new DAX (Power BI's built-in sparkline feature just re-renders the existing measure over time) | No | ☐ |
| YoY Combo Chart | `Total Revenue`, `YoY Revenue Growth %` | Existing measures, unchanged | No | ☐ |
| Market Donut | `Market`, `Total Revenue`, `Market % of Total` | `Total Revenue` reused directly; `Market % of Total` is new but is defined as `DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(regions[market])))` — it **wraps** `[Total Revenue]`, it does not recompute `SUM(orders[sales])` independently | Yes, but wraps an existing measure rather than duplicating logic | ☐ |
| Sub-Category Bar Chart (custom tooltip page) | `Total Revenue`, `Total Profit`, `Profit Margin %` | All three are existing, already-validated measures — the tooltip page adds no new DAX at all | No | ☐ |

**Result of this review: only one new measure exists anywhere in
Page 1's tooltips (`Market % of Total`), and it is explicitly built
by referencing `[Total Revenue]` rather than duplicating the
underlying `SUM()` — consistent with the single-source-of-truth
principle established since `docs/metric_dependencies.md`.** If a
future page ever needs a new tooltip measure, the same rule applies:
wrap an existing measure, never re-aggregate a raw column
independently, unless there's a documented reason the existing
measure genuinely can't be reused.

## Sign-Off

Page 1 is considered fully validated only when Sections A, B, and C
are **all** checked — a passing Section A alone (correct numbers on
an untouched page) is necessary but not sufficient, per the review
question that prompted this document.
