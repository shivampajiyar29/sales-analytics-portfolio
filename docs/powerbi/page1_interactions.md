# Page 1 Interactions — Detailed Matrix

Power BI's **Edit Interactions** feature (Format tab → Edit
Interactions) lets you set, for every pair of visuals on a page,
exactly how clicking one affects the other: **Filter** (hide
non-matching data), **Highlight** (dim non-matching data but keep it
visible), or **None** (no effect). Left to defaults, Power BI applies
Filter everywhere — this document specifies where the default is
kept and where it's deliberately overridden, and why.

## Interaction Matrix

| Source Visual (clicked) | Target Visual | Setting | Why |
|---|---|---|---|
| Year Slicer | KPI Cards, Combo Chart, Donut, Bar Chart | Filter (default) | Standard slicer behavior — no override needed |
| Market Slicer | KPI Cards, Combo Chart, Donut, Bar Chart | Filter (default) | Same |
| Category Slicer | KPI Cards, Combo Chart, Donut, Bar Chart | Filter (default) | Same |
| YoY Combo Chart (click a year) | KPI Cards | Filter (default) | Cards should show that year's numbers, not a highlighted subset of an aggregate |
| YoY Combo Chart (click a year) | Market Donut | Filter (default) | Donut should re-slice to that year's market split |
| YoY Combo Chart (click a year) | Sub-Category Bar Chart | Filter (default) | Same reasoning |
| **Market Donut (click a market slice)** | **YoY Combo Chart** | **Highlight (override)** | The combo chart's whole point is the company-wide revenue trend. Setting this to Filter would shrink the chart to one market's bars, losing the "company-wide" framing entirely. Highlight instead shades the selected market's portion **within** each year's full-height bar — preserving total context while still showing the market's contribution |
| Market Donut (click a market slice) | Sub-Category Bar Chart | Filter (default) | Here Filter is correct: seeing which sub-categories perform well *specifically within* the selected market is a meaningful, different question than the combo chart's total-trend framing |
| Market Donut (click a market slice) | KPI Cards | Filter (default) | Cards should reflect the selected market's actual numbers |
| Sub-Category Bar Chart (left-click a bar) | KPI Cards | Filter (default) | Standard |
| Sub-Category Bar Chart (left-click a bar) | Market Donut | Filter (default) | Shows which markets buy that specific sub-category |
| Sub-Category Bar Chart (left-click a bar) | YoY Combo Chart | **Highlight (override)** | Same reasoning as the donut→combo override: preserves the total revenue trend shape while shading the selected sub-category's contribution per year, rather than replacing the chart with a single sub-category's much smaller trend line |
| KPI Cards (any) | *(all other visuals)* | N/A | Card visuals do not support outbound cross-filtering in Power BI — this row exists to document that omission is intentional, not an oversight |

## Right-Click Drill-Through Is Independent of Left-Click Filtering

The Sub-Category Bar Chart's drill-through to Product Analysis (per
`page1_executive_summary.md`, section 4) is triggered by a
**right-click**, which is entirely independent of the left-click
Filter/Highlight settings above. A user can left-click a bar to
cross-filter the rest of Page 1, and separately right-click the same
bar to drill through — the two behaviors don't conflict or need to
be configured together.

## Confirming the Dynamic Title Responds to Interactions (Not Just Slicers)

The `Executive Summary Title` measure has no `ALL()`/`CALCULATE`
override stripping filter context, so it responds not only to the
3 slicers but also to **every** cross-filter interaction in the
matrix above — clicking a donut slice or a bar chart bar changes
`[Total Revenue]` and `[Profit Margin %]`'s filter context exactly
the same way a slicer selection would, so the title updates
identically in both cases. This is a specific, testable claim — see
`page1_validation.md`, Section B, for the exact click-through test
that confirms it empirically rather than by DAX semantics alone.

## Explicit Non-Interactions (documented so they're not mistaken for bugs)

- The 3 slicers do not filter **each other** (Power BI's default —
  slicers are typically excluded from each other's interaction
  targets automatically). This is expected: selecting a Year should
  not hide Market slicer options that happen to have no data in that
  year, since a stakeholder exploring "what if" scenarios (e.g.,
  checking whether Canada had any 2011 orders at all) needs to still
  see Canada as a selectable option even if the answer is "zero."
