# Step 8, Part 2: Base Measures — Build & Validation Guide

## Prerequisite

Part 1's data model is built and its full validation checklist
passed (`docs/powerbi/step8_part1_data_model_build_guide.md`). Do not
start this part otherwise — a wrong row count in Part 1 would make
any measure validation here meaningless.

## Build Steps

1. In the Fields pane, right-click the `orders` table → **New
   Measure**.
2. Paste in the DAX for `Total Revenue` from
   `powerbi/dax/base_measures.dax` (everything after `Total Revenue =`).
3. With the new measure selected, go to the **Measure tools** ribbon
   tab: set **Format** to Currency, 2 decimal places. In the
   **Properties** pane (View → Properties if not visible), set
   **Home table** display folder to `Revenue`.
4. Repeat steps 1–3 for the remaining 4 measures, using the folder
   assignments noted in each measure's comment block in
   `base_measures.dax` (`Total Profit` → Profitability,
   `Distinct Order Count` → Volume, `Total Customers` → Customer,
   `Estimated Discount Cost` → Profitability). Build
   `Distinct Order Count` and `Total Customers` on their respective
   tables (`orders` and `customers`) — a measure can technically live
   on any table, but placing it on the table whose column it
   aggregates keeps the model organized and matches
   `docs/powerbi/measure_catalog.md`.

## Validation Steps

1. Create a blank **Card** visual on a scratch area of any page (to
   be deleted later, or kept as the seed of the actual KPI Tracking
   page in Step 9).
2. Add `Total Revenue` to the Card. **Confirm no slicers/filters are
   applied anywhere on the page** — this must be the company-wide,
   unfiltered value.
3. Compare the displayed value against `docs/dax_validation.md` row 1.
   Expected: **$12,642,507.25** (±$0.01 rounding tolerance).
4. Repeat for `Total Profit` (row 2, expect $1,467,456.55),
   `Distinct Order Count` (row 4, expect 25,035), `Total Customers`
   (row 11, expect 1,590).
5. For `Estimated Discount Cost`: add a **Year slicer** (from
   `DateTable[Year]`), filter to **2014**, add the measure to a Card.
   Compare against row 13: expect **~$793,211** (this one has a wider
   tolerance since it's disclosed as an estimate, not an exact figure
   — see the measure's own comment in `base_measures.dax`).

## If a Value Doesn't Match

Follow `docs/data_lineage.md`'s stage-by-stage order. For base
measures specifically, the two most likely DAX-specific causes (per
`docs/dax_validation.md`'s failure-mode list) are:

- **Wrong table/column referenced** — e.g. accidentally typing
  `orders[profit]` in the `Total Revenue` measure. Re-check each
  formula character-for-character against `base_measures.dax`.
- **A filter silently applied to the Card visual or page** (e.g. a
  slicer left over from testing) — remove all filters and re-check
  before assuming the DAX itself is wrong.

## Update the Measure Catalog

Once all 5 measures are built and validated, update
`docs/powerbi/measure_catalog.md`'s status column for these 5 rows
from 📋 Planned to ✅ Validated.

## What's Next

**Step 8, Part 3: Derived Measures** — `Profit Margin %`,
`Average Order Value`, `Prior Year Revenue`, `YoY Revenue Growth %`,
`Repeat Customers`, `Orders per Customer`, `Repeat Customer Rate %` —
each referencing the base measures built here, validated against
`dax_validation.md` rows 3, 5, 6–9, 12.
