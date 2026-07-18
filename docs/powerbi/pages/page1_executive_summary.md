# Page 1: Executive Summary — Full Specification

**Wireframe:** [`page1_executive_summary.svg`](../wireframes/page1_executive_summary.svg)
**Mobile wireframe:** [`page1_executive_summary_mobile.svg`](../wireframes/page1_executive_summary_mobile.svg)

---

## 1. Layout (Desktop, 1280×720)

Four horizontal bands, top to bottom:
1. **Title band** (60px) — page title + dynamic subtitle
2. **Slicer band** (50px) — Year, Market, Category slicers
3. **KPI card row** (90px) — 4 cards: Total Revenue, Total Profit, Profit Margin %, Average Order Value
4. **Chart row** (240px) — YoY Revenue combo chart (left, 610px wide) + Market Contribution donut (right, 610px wide)
5. **Bottom band** (205px, full width) — Best/Worst Sub-Categories bar chart

This top-to-bottom flow deliberately mirrors an inverted pyramid: the
single most important numbers (KPI cards) sit highest and biggest,
supporting trend/composition charts sit in the middle, and the most
actionable/detailed visual (the sub-category bar chart, which drives
a drill-through) sits at the bottom where a viewer lands after
already having the headline numbers.

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| 4 KPI Cards | Card | `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Average Order Value]` | EXEC-01 |
| YoY combo chart | Line and clustered column chart | X: `DateTable[Year]`; Column Y: `[Total Revenue]`; Line Y (secondary axis): `[YoY Revenue Growth %]` | EXEC-02 |
| Market donut | Donut chart | Legend: `regions[market]`; Values: `[Total Revenue]` | EXEC-06 |
| Sub-category bar | Horizontal bar chart | Y: `products[sub_category]`; X: `[Profit Margin %]` | EXEC-05 |

## 3. DAX Measures Behind Each Visual

All from `powerbi/dax/base_measures.dax` and `derived_measures.dax`
(Step 8, Parts 2–3) — no new measures are introduced on this page:

- `Total Revenue`, `Total Profit`, `Profit Margin %`, `Average Order Value` → 4 KPI cards
- `Total Revenue`, `YoY Revenue Growth %` → combo chart
- `Total Revenue` (filtered by market via the donut's own legend field) → donut chart
- `Profit Margin %` (filtered by sub-category via the bar chart's own axis field) → bar chart

**One new measure needed for this page specifically** (a dynamic
title, per `docs/powerbi/measure_catalog.md`'s Dynamic Title Measures
section):

```dax
Executive Summary Title =
"Revenue: " & FORMAT([Total Revenue], "$#,##0") &
" | Margin: " & FORMAT([Profit Margin %], "0.0%")
```

Bind this measure to the page/title text box via **Format visual →
Title → Conditional formatting (fx) → Field value**, not as static
text — this is what makes the subtitle in the wireframe
(`[Dynamic Title Measure: ...]`) actually update as slicers change
(Functional Requirement FR-6 in `docs/dashboard_requirements.md`).

## 4. Interactions & Drill-Through

- **Slicers** (Year, Market, Category) cross-filter all 4 visuals on
  the page by default (Power BI's standard behavior for visuals
  sharing the same underlying model — no special configuration
  needed beyond adding the slicers).
- **Drill-through:** right-clicking a bar in the sub-category chart
  → "Drill through → Product Analysis" navigates to Page 4, carrying
  the selected `sub_category` as a filter. Configure this by adding
  `products[sub_category]` as a **drill-through field** on the
  Product Analysis page's drill-through well (Format pane), per
  Functional Requirement FR-3.
- **Cross-filtering between visuals on the same page**: clicking a
  slice of the Market donut filters the sub-category bar chart and
  the KPI cards (Power BI default single-directional highlight/filter
  behavior — no bidirectional relationship required, consistent with
  `docs/powerbi/data_model_relationships.md`).

## 5. Conditional Formatting Rules

| Visual | Rule | Rationale |
|---|---|---|
| Sub-category bar chart | Data colors: `[Profit Margin %] >= 0` → `#2E7D32` (green); `< 0` → `#C62828` (red) | Per `visualization_guidelines.md`'s rule: red/green reserved strictly for performance signaling |
| Total Profit card | Font color: value `< 0` → `#C62828`; else default text color (not forced green) | Only the negative case needs a color call-out; a positive profit doesn't need to "shout" green on every refresh |
| YoY combo chart line | Data color: fixed `#4C72B0` (not conditional) | This line represents revenue growth trend generally, not a single pass/fail signal — conditional coloring isn't appropriate here |

**Explicit non-rule:** the Market donut uses category colors (one
per market), which are **not** conditionally formatted red/green,
consistent with the palette rule that categorical colors and
performance-signal colors must never overlap.

## 6. Tooltip Design

- **KPI Cards:** default tooltip disabled (cards don't benefit from
  hover tooltips the way charts do); instead, each card's built-in
  "Show as line/area chart under the value" sparkline option is
  enabled where available, giving an at-a-glance trend without
  needing a hover.
- **YoY combo chart:** tooltip shows `Year`, `Total Revenue`
  (formatted as currency), and `YoY Revenue Growth %` (formatted as
  percentage, with the known BLANK-for-2011 case displaying as "N/A"
  via the tooltip's own field formatting rather than a raw blank).
- **Market donut:** tooltip shows `Market`, `Total Revenue`, and a
  calculated "% of Total" — added via a tooltip-specific measure
  `Market % of Total = DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(regions[market])))`,
  since the donut's default percentage-of-whole tooltip only works
  cleanly when nothing else on the page is already filtering `regions`.
- **Sub-category bar chart:** a **custom tooltip page** (a hidden
  report page sized as a tooltip, per Power BI's tooltip page
  feature) showing `sub_category`, `Total Revenue`, `Total Profit`,
  and `Profit Margin %` together — richer than a single-measure
  default tooltip, since this chart is the one driving a
  drill-through decision and benefits from more context before a
  user commits to drilling in.

## 7. Mobile Layout Considerations

Per the mobile wireframe: Power BI's **Mobile Layout view** (View tab
→ Mobile Layout) requires manually arranging visuals for a
360×640-ish phone canvas — it does not auto-generate from the desktop
layout.

- KPI cards stack **vertically, full-width**, reduced to only 3 of
  the 4 (Total Revenue, Profit Margin %, Average Order Value) —
  Total Profit is dropped from the mobile view specifically because
  Profit Margin % already communicates profitability, and 4 stacked
  cards plus 2 charts would require excessive scrolling on a phone
  screen. This is a deliberate prioritization decision, not an
  oversight.
- The YoY trend chart and sub-category bar chart are kept (both
  drive real decisions), each resized full-width.
- **The Market donut chart is dropped entirely from mobile.** A
  donut with 7 slices (per `EXEC-06`'s 7 markets) is genuinely hard
  to read on a small screen — per `visualization_guidelines.md`'s
  chart-type rule, a donut is only appropriate at ≤6 categories, and
  even at that limit, screen real estate on mobile makes a full bar
  chart alternative unlikely to fit either. Rather than force a
  degraded version of this visual onto mobile, it's cut — the
  underlying data remains fully accessible via drill-through/other
  pages.
- Slicers become a mobile-native filter icon (Power BI's mobile app
  renders slicers as a slide-out filter panel automatically) rather
  than the inline slicer band used on desktop.

## 8. Validation Checklist

| Visual/Measure | Expected Value | Cross-Check Source | Confirmed? |
|---|---|---|---|
| `Total Revenue` card | $12,642,507.25 | SQL EXEC-01, Python `company_snapshot()`, DAX validated in Step 8 Part 2 | ☐ |
| `Total Profit` card | $1,467,456.55 | Same as above | ☐ |
| `Profit Margin %` card | 11.61% | Same as above | ☐ |
| `Average Order Value` card | $504.99 | Same as above | ☐ |
| YoY combo chart, 2012–2014 bars | +18.50%, +27.20%, +26.25% | SQL EXEC-02, Python `yoy_growth()`, DAX validated in Step 8 Part 3 | ☐ |
| YoY combo chart, 2011 | Blank/N/A, not 0% | Same as above — this is the specific edge case to visually confirm on the chart itself, not just in a Card | ☐ |
| Market donut, APAC slice | 28.36% of total | SQL EXEC-06 | ☐ |
| Market donut, Canada slice | 0.53% of total (visibly the smallest sliver) | SQL EXEC-06 | ☐ |
| Sub-category bar, Tables | −8.46%, shown in red | SQL EXEC-05 / SALES-01 | ☐ |
| Sub-category bar, Paper | +24.24%, shown in green, longest bar | SQL EXEC-05 | ☐ |
| Drill-through from Tables bar | Navigates to Product Analysis, pre-filtered to `sub_category = "Tables"` | Manual click-test | ☐ |

This page is considered complete only when every row above is
checked against the actual `.pbix` build — consistent with how
`docs/dax_validation.md` treats measure validation, extended here to
whole-visual validation.
