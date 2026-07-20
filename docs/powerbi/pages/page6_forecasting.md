# Page 6: Forecasting — Specification

## Business Summary

**Business Question:** What does the trend suggest about near-term
revenue, and how should that inform operational planning?

**Key Findings:**
- Revenue shows a clear, accelerating upward trend across all 4
  years of data, with no sign of plateau — the 3-month moving average
  makes this visible without the noise of month-to-month swings
  (FIN-03).
- **Q4 is consistently the strongest quarter every single year** in
  the dataset (EXEC-04) — this is a *confirmed seasonal pattern*, not
  a guess, which matters directly for how the forecast should be
  configured (see Section 3 below).
- The forecast projection should be read as a **range** (the
  confidence band), not a single point estimate — this far beyond the
  observed data, a single number would overstate certainty the
  underlying data doesn't support.

**Business Recommendation:** Use the forecast's confidence range to
inform Q4 inventory/staffing planning specifically
(`business_recommendations.md`, Recommendation #7), rather than
planning around a single projected figure.

---

**Wireframe:** [`page6_forecasting.svg`](../wireframes/page6_forecasting.svg) · **Mobile:** [`page6_forecasting_mobile.svg`](../wireframes/page6_forecasting_mobile.svg)

## Removed Visuals (categorized)

| Visual | Reason | Detail |
|---|---|---|
| EXEC-02 (Annual revenue trend) | **[Duplicate insight]** | Already Page 1's hero visual; the monthly hero chart here is a finer-grained superset that additionally carries the forecast projection Page 1 doesn't have |

**EXEC-04 (Quarterly revenue) was *not* removed** — despite covering
similar ground to the monthly hero chart, it survives the test
because it operates at the actual planning cadence
(`business_recommendations.md`'s Q4 staffing/inventory
recommendation is a quarterly decision, not a monthly one) which the
noisier monthly view doesn't communicate as clearly. Kept and
explicitly reframed as the "translate the forecast into planning
terms" companion visual, not a redundant second revenue chart.

## 1. Layout

Hero chart (monthly trend + moving average + forecast) on top, full
width, largest. Quarterly planning view below it, smaller — the hero
answers "where is revenue headed," the companion answers "what does
that mean for the next quarter's operations."

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| Monthly Trend + Forecast (hero) | Line chart with Power BI's native **Forecast** analytics feature | X: `DateTable[Date]` (by month); Y: `[Total Revenue]`, secondary line: `[Moving Avg Revenue (3M)]` (new) | FIN-03 |
| Quarterly Planning View | Column chart | X: `DateTable[YearQuarter]`; Y: `[Total Revenue]` | EXEC-04 |

## 3. DAX — One New Measure, Still Delegating to `[Total Revenue]`

```dax
Moving Avg Revenue (3M) =
AVERAGEX(
    DATESINPERIOD('DateTable'[Date], LASTDATE('DateTable'[Date]), -3, MONTH),
    [Total Revenue]
)
```

This is the **only new measure this page needs** — a genuine
requirement, since none of the 12 existing core measures compute a
trailing average. Worth being explicit about *how* it's built,
though: `AVERAGEX` iterates over the trailing 3-month date window and
calls **`[Total Revenue]`** (the same already-validated measure used
everywhere else in this dashboard) at each point — it does **not**
recompute `SUM(orders[sales])` independently. Even a measure that has
to be new still reuses the single source of truth for "what counts as
revenue," rather than introducing a second, parallel definition. This
mirrors the exact pattern Python's `yoy_growth()` and the SQL
`FIN-03` query already established in Steps 6–7 for the same
calculation — three tools, one formula, applied consistently.

- Quarterly Planning View: `[Total Revenue]` — existing, no changes.

## 4. Power BI Forecast Feature — Specific Configuration Guidance

This is a genuinely different kind of page from Pages 1–5: the
"forecast" isn't a DAX measure at all — it's a built-in analytics
feature (Analytics pane -> Forecast, available on line charts) that
Power BI computes visually, using exponential smoothing. Three
configuration decisions matter here, informed directly by what's
already been validated in this project rather than left at default:

1. **Seasonality: set explicitly to 12 (months), not auto-detect.**
   Auto-detection can miss a seasonal signal, especially with only 48
   monthly data points. Since Q4 seasonality is already a *confirmed*
   finding (EXEC-04, Step 6) rather than a guess, telling the
   algorithm explicitly is more reliable than hoping it infers the
   same pattern independently.
2. **Apply the Forecast only to the `[Total Revenue]` line, not the
   moving average line** — applying it to both would clutter the
   chart with two forecast bands answering the same underlying
   question redundantly.
3. **Confirm this feature works in Power BI Desktop's free tier**
   (it does — Forecast is not a Pro-only feature, unlike scheduled
   refresh, which `docs/data_refresh.md` already flagged as requiring
   a paid tier). Worth confirming explicitly rather than assuming,
   consistent with how every other tooling boundary in this project
   has been checked rather than presumed.

**Tool limitation to flag honestly:** Power BI's Forecast feature
does not natively support a category-by-category forecast in the
same visual (e.g., forecasting each product category's revenue
separately, all on one chart) — it forecasts the single series it's
applied to. This is fine for this page's purpose (a single
company-wide revenue forecast), but is worth knowing as a boundary if
a future page ever wanted, say, a per-region forecast — that would
require either separate small-multiple charts (one Forecast per
region) or a genuinely custom DAX-based forecasting model, not the
built-in feature.

## 5. Interactions & Drill-Through

Standard Filter cross-filtering only. No drill-through — consistent
with Pages 4–5, this page's forward-looking, aggregate nature doesn't
have a natural "drill into one thing" follow-up question within this
dashboard's scope.

## 6. Conditional Formatting

- Hero chart: `[Total Revenue]` line in primary blue (`#4C72B0`),
  moving average in a neutral dashed gray, forecast segment in a
  lighter blue with a shaded confidence band — no red/green signaling
  on this page at all, since there's no "good vs. bad" binary here,
  just a trend and its uncertainty range.
- Quarterly view: all bars in primary blue, with Q4 bars specifically
  highlighted in `#DD8452` (the Furniture/secondary accent color,
  repurposed here simply to draw the eye — not tied to any
  category meaning on this page) to visually anchor the seasonality
  finding without implying a performance judgment.

## 7. Tooltip Design

Default tooltips on both visuals — the hero chart's tooltip
additionally shows the forecast's confidence interval bounds (upper
and lower), which Power BI's Forecast feature surfaces automatically
without any custom configuration.

## 8. Mobile Layout

Both visuals kept, stacked full-width — neither a wide table nor a
many-category chart, both scale down reasonably, consistent with
Page 4's "nothing dropped" precedent for similar reasons.

## 9. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| Hero chart, November 2014 | $555,279.30 (highest single month in the dataset) | FIN-03 | ☐ |
| Hero chart, 3-month moving avg, Oct–Dec 2014 | $453,514.81 -> $486,401.19 -> $493,730.00 | FIN-03 | ☐ |
| Forecast seasonality setting | Manually set to 12, not left on auto-detect | Manual configuration check | ☐ |
| Quarterly view, every Q4 | Visibly the tallest bar within its year | EXEC-04 | ☐ |
| Quarterly view, Q4 2014 | $1,481,190.01 | EXEC-04 | ☐ |
