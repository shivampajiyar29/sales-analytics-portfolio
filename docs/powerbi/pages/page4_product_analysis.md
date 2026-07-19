# Page 4: Product Analysis — Specification

## Business Summary

**Business Question:** Which product categories and sub-categories
deserve more catalog/inventory investment, and which combine
meaningful scale with weak profitability in a way that demands
attention?

**Key Findings:**
- Technology leads profit margin **every single year** in the
  dataset (13.2–14.5%), while Furniture is persistently weakest
  (6.5–7.5%) — a sustained pattern across 4 years, not a one-off
  (EXEC-03).
- Tables is the only sub-category losing money outright (−8.46%
  margin) — and it's not a small, ignorable line: at $757K revenue,
  it's the **8th-largest of 17 sub-categories**, a meaningfully large
  base to be losing money on (SALES-01, cross-referenced with
  revenue data verified directly against the database for this page).
- Two other sub-categories combine large revenue with weak margin —
  **Chairs** ($1.5M revenue, 9.35% margin) and **Storage** ($1.1M,
  9.62%) — while the *highest*-margin sub-category, Paper (24.24%),
  sits on a comparatively small $244K revenue base. Margin ranking
  alone (as shown on Page 1) doesn't reveal this — a sub-category
  needs to be evaluated on **both** dimensions together to know where
  attention is actually most urgent.

**Business Recommendation:** Prioritize margin review for Tables,
Chairs, and Storage specifically — in that order of urgency, weighing
both their revenue scale and margin weakness — rather than treating
all sub-categories below a margin threshold as equally important.
This refines `business_recommendations.md`, Recommendation #2, with a
clearer priority order than "review Tables" alone conveyed.

---

**Wireframe:** [`page4_product_analysis.svg`](../wireframes/page4_product_analysis.svg) · **Mobile:** [`page4_product_analysis_mobile.svg`](../wireframes/page4_product_analysis_mobile.svg)

**Design note — this page uses only 2 visuals, not 4.** Applying the
test from project review directly: *if I removed this visual, would
someone lose a decision-making capability?*

- A **treemap** (category -> sub-category -> product, sized by
  revenue) was in the original plan (`dashboard_mapping.md`). Cut for
  two reasons: (1) Power BI's native Treemap visual only colors by
  categorical grouping, not by a continuous measure like margin — it
  technically can't deliver the "size = revenue, color = margin"
  combination that would make it non-redundant with visuals already
  on Pages 1–2; (2) without that combination, it would just be a
  fancier version of information already shown elsewhere.
- The **loss-making high-volume products table** (SALES-06) was
  already fully shown on Page 2. Repeating it here — with no new
  lens — would fail the removal test outright: nobody loses a
  capability if a duplicate table is removed.
- What replaced the treemap is a **new combination view** (below)
  that genuinely earns its place: revenue and margin shown together,
  at the sub-category grain, which no existing visual anywhere in
  the dashboard does.

## 1. Layout

Two full-width visuals stacked vertically — a strategic trend view on
top (has this category leadership pattern been consistent over
time?), and the new revenue-vs-margin combination view below (which
specific sub-categories deserve the most urgent attention right now?).

## 2. Exact Visuals

| Visual | Type | Fields | Maps To |
|---|---|---|---|
| Category Revenue & Margin Trend | Clustered column (revenue) + line (avg margin) combo | X: `DateTable[Year]`; Column Y: `[Total Revenue]`, legend `products[category]`; Line Y: `[Profit Margin %]` | EXEC-03 |
| Sub-Category Revenue vs. Margin | Scatter plot, one dot per sub-category | X: `[Total Revenue]`; Y: `[Profit Margin %]`; Details: `products[sub_category]`; Size: `[Total Profit]` | New combination — extends EXEC-05 with the revenue dimension |

**No new measures required.** Both visuals use only `[Total Revenue]`
and `[Profit Margin %]`, already validated in Step 8. This page adds
zero new DAX — the insight comes entirely from a new **visual
combination** of two existing, already-validated measures, which is
worth noting explicitly: not every new insight requires new
calculation logic.

## 3. DAX Behind Each Visual

- Category trend: `[Total Revenue]`, `[Profit Margin %]` — both existing.
- Scatter plot: `[Total Revenue]` (X), `[Profit Margin %]` (Y), `[Total Profit]` (point size) — all three existing, no new formulas.

## 4. Interactions & Drill-Through

- Standard Filter cross-filtering between slicers and both visuals.
- **No drill-through on this page.** Per `page3_regional_analysis.md`'s
  precedent, drill-through paths are kept deliberately rare across
  the whole dashboard (2 total, both already placed on Pages 1 and
  3) so each one signals a genuine, considered navigation need — this
  page doesn't have one: there's no natural "drill from a
  sub-category into X" question this dashboard's scope answers that
  isn't already addressed by simply switching to Page 2.

## 5. Conditional Formatting

- Scatter plot points: colored by margin sign — red (`#C62828`) for
  Tables (the one negative point), green (`#2E7D32`) shading toward
  darker green for higher-margin points — a gradient scale on the
  positive side (not binary), since 16 of 17 sub-categories are
  profitable and a binary red/green split would waste the color
  channel on distinguishing "very profitable" from "somewhat
  profitable," which isn't the urgent question this page answers.
- Category trend chart: fixed category colors (`#4C72B0` Technology,
  `#DD8452` Furniture, `#55A868` Office Supplies), consistent with the
  palette established in `python/utils/chart_export.py` back in Step
  7 — the same three colors mean the same three categories in the
  Python EDA charts and the Power BI dashboard.

## 6. Tooltip Design

- Category trend: default tooltip (Year, Category, Revenue, Margin %) — sufficient, no custom page needed.
- Scatter plot: tooltip shows `sub_category`, `[Total Revenue]`,
  `[Profit Margin %]`, and `[Total Profit]` together — this is the
  one place on this page where a slightly richer-than-default tooltip
  earns its place, since a viewer hovering a dot needs all three
  numbers at once to understand why that point is positioned where
  it is (Power BI's default tooltip for a scatter plot already
  includes all fields used in the visual, so no custom tooltip page
  configuration is actually required — this happens automatically).

## 7. Mobile Layout

**Both visuals are kept on mobile**, unlike every previous page,
which each dropped at least one visual. Neither visual here is a wide
table or a many-category donut — a combo chart and a scatter plot
both scale down to a phone-width canvas reasonably well, and both are
essential to this page's two-part question (persistent pattern? +
urgent priority?). Dropping either would leave half the page's
business question unanswered on mobile, which the earlier pages'
cuts were careful never to do.

## 8. Validation Checklist

| Visual | Expected Value | Source | Confirmed? |
|---|---|---|---|
| Category trend, Technology margin, every year | Highest of the 3 categories in all 4 years (13.2–14.5%) | EXEC-03 | ☐ |
| Category trend, Furniture margin, every year | Lowest of the 3 categories in all 4 years (6.5–7.5%) | EXEC-03 | ☐ |
| Scatter plot, Tables | Revenue $757,042.17, Margin −8.46%, shown in red | SALES-01 + verified query (this page) | ☐ |
| Scatter plot, Paper | Revenue $244,291.85, Margin +24.24% (highest, but smallest revenue of the profitable group) | Verified query (this page) | ☐ |
| Scatter plot, Chairs | Revenue $1,501,682.16, Margin +9.35% | Verified query (this page) | ☐ |
| Scatter plot, Storage | Revenue $1,127,086.68, Margin +9.62% | Verified query (this page) | ☐ |
