# Page 7: KPI Tracking — Specification

## Business Summary

**Business Question:** Are our core unit economics — order value and
margin — stable, improving, or eroding as the business has scaled?

**Key Findings:**
- Average Order Value has stayed essentially flat (~$500) across all
  4 years and every customer segment, while total revenue nearly
  doubled purely from order volume growth (FIN-01, deferred here from
  Page 5). This is the company-wide confirmation of a finding first
  surfaced at the segment level.
- Profit margin has stayed within a **stable 10–13% band across all
  16 quarters** in the dataset — no long-term erosion despite revenue
  scaling significantly (FIN-06). Stable unit economics at greater
  scale is a reassuring signal, not a red flag.
- Estimated discount cost has grown from ~$462K (2011) to ~$793K
  (2014) — tracking this trend going forward is how leadership will
  know whether Recommendation #1 (capping discounts at 20%) is
  actually working once implemented (FIN-04).

**Business Recommendation:** Treat this page as the ongoing scorecard
for `business_recommendations.md`'s two most consequential
recommendations — #1 (discount cap) and #9 (growth strategy should
target acquisition, not per-order spend) — re-checking it each
reporting period rather than treating either recommendation as a
one-time fix.

---

**Wireframe:** [`page7_kpi_tracking.svg`](../wireframes/page7_kpi_tracking.svg) · **Mobile:** [`page7_kpi_tracking_mobile.svg`](../wireframes/page7_kpi_tracking_mobile.svg)

## Why This Page Is Not Just Page 1 Again

Page 1 (Executive Summary) answers "what's our current state?" — a
snapshot. This page answers "is our current state stable, and is it
moving in the right direction?" — a trend. That distinction is what
justifies this page existing at all despite using some of the same
underlying measures as Page 1; without it, a KPI Tracking page would
just be a slower, later repeat of the first page a viewer already saw.

## Removed Visuals (categorized)

| Visual | Reason | Detail |
|---|---|---|
| EXEC-01 KPI snapshot cards | **[Duplicate insight]** | Page 1 already owns the current-state framing; repeating plain cards here doesn't serve this page's distinct trend-tracking job |
| Repeat Customer Rate gauge | **[Duplicate insight]** | Already shown on Page 5. A year-by-year trend version was considered, but would require a **new, unvalidated** computation this late in the project — introducing unchecked logic at the finish line isn't good practice, so it was left out rather than rushed in |

## 1. Layout

AOV trend as the hero (full width, on top) — the clearest "here's
what stability looks like" visual. Two supporting trend charts below
it, side by side: margin stability (context/reassurance) and discount
cost trend (an active thing to keep watching).

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| AOV Trend (hero) | Line chart with a flat reference band | X: `DateTable[Year]`; Y: `[Average Order Value]`; band: ~$490-$510 | FIN-01 |
| Quarterly Margin Trend | Line chart with a reference band | X: `DateTable[YearQuarter]`; Y: `[Profit Margin %]`; band: 10%-13% | FIN-06 |
| Estimated Discount Cost by Year | Column chart | X: `DateTable[Year]`; Y: `[Estimated Discount Cost]` | FIN-04 |

**Zero new measures required.** All three visuals reuse
`[Average Order Value]`, `[Profit Margin %]`, and
`[Estimated Discount Cost]` — every one already validated in Step 8.
This closes out Step 9 on the same note Pages 4 and 5 already
established: the core 12-measure library, built once and validated
early, has been sufficient for the large majority of this 7-page
dashboard's visuals without needing page-specific new DAX.

## 3. DAX Behind Each Visual

- AOV trend: `[Average Order Value]` — existing.
- Margin trend: `[Profit Margin %]` — existing (the same measure
  driving Page 1's card, Page 3's regional comparison, and Page 4's
  scatter — now shown as a trend rather than a single point or
  ranking).
- Discount cost chart: `[Estimated Discount Cost]` — existing (the
  same measure already powering Page 2's dynamic title text, now
  given its own visual for the first time).

## 4. Interactions & Drill-Through

Standard Filter cross-filtering only. No drill-through — a
scorecard/tracking page doesn't have a natural "drill into one
thing" action within this dashboard's scope, consistent with Pages
4, 5, and 6.

## 5. Conditional Formatting

- AOV and Margin trend charts: reference bands shown as a shaded gray
  region (not red/green) — these charts aren't flagging a
  pass/fail state, they're showing "here's the normal range, and
  we're staying inside it," which is a fundamentally different visual
  message than the red/green performance signaling used elsewhere.
- Discount Cost chart: bars shaded progressively darker red
  (`#C62828` family) as the value grows year over year — this is the
  one visual on this page that *is* meant to prompt concern/attention
  (rising cost), so it's the only one using the red palette here.

## 6. Tooltip Design

Default tooltips throughout — consistent with the lean approach
established from Page 3 onward. No custom tooltip pages needed; none
of these three visuals drive a decision that benefits from extra
hover context beyond the value and its period.

## 7. Mobile Layout

AOV trend and Margin trend are kept (both directly support the two
recommendations this page tracks). **The Discount Cost chart is
dropped on mobile** — it's the newest, least battle-tested visual of
the three (first time shown as its own chart rather than embedded in
a title), and the two kept charts already carry this page's two most
important messages (unit economics are stable) within a tighter
mobile screen budget.

## 8. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| AOV trend, all 4 years | $508.89, $501.11, $506.73, $504.03 (all within an ~$8 band) | FIN-01 | ☐ |
| Margin trend, full range across 16 quarters | 10.13%–13.11% | FIN-06 | ☐ |
| Discount cost, 2011 | ~$462,342 | FIN-04 | ☐ |
| Discount cost, 2014 | ~$793,211 (highest, shown in the darkest red) | FIN-04 | ☐ |
