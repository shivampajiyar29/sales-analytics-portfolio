# Step 8, Part 3: Derived Measures — Build & Validation Guide

## Prerequisite

All 5 base measures from Part 2 are built and validated (status
✅ in `docs/powerbi/measure_catalog.md`). Every measure here
references at least one base measure by name — building these first
would produce errors or silently wrong results.

## Build Order (matters here, unlike Part 2)

Build in this specific order, since some derived measures reference
other derived measures:

1. `Profit Margin %`
2. `Average Order Value`
3. `Prior Year Revenue`
4. `YoY Revenue Growth %` (references `Prior Year Revenue` — must exist first)
5. `Repeat Customers`
6. `Orders per Customer`
7. `Repeat Customer Rate %` (references `Repeat Customers` — must exist first)

For each: New Measure on an appropriate table (Profitability-folder
measures on `orders`, Customer-folder measures on `customers` is a
reasonable default), paste the DAX from
`powerbi/dax/derived_measures.dax`, set Format and Display Folder per
that file's comments.

## Validation Steps

1. **`Profit Margin %`**: unfiltered Card. Expect **11.61%** (row 3).
2. **`Average Order Value`**: unfiltered Card. Expect **$504.99** (row 5).
3. **`Prior Year Revenue`**: this one needs a sanity check rather than
   a single expected value — put `DateTable[Year]` and
   `Prior Year Revenue` in a table visual. The 2013 row should show
   the *same* number as `Total Revenue` filtered to 2012
   ($2,677,439.91). If every row shows blank, the Date table almost
   certainly isn't marked correctly (Part 1, step 6) — go fix that
   before continuing.
4. **`YoY Revenue Growth %`**: same table visual, add this measure as
   a column. Check all four rows against **rows 6–9**: 2012 = +18.50%,
   2013 = +27.20%, 2014 = +26.25%, **2011 = blank (not 0.00%)**. That
   last one is the important check — if 2011 shows 0.00% instead of
   blank, something is overriding `DIVIDE()`'s default blank
   propagation (e.g., a stray `+0` or `IFERROR` wrapping the formula
   that shouldn't be there).
5. **`Repeat Customers`**: unfiltered Card. Expect **1,580**.
6. **`Repeat Customer Rate %`**: unfiltered Card. Expect **99.37%**
   (row 12).

## If `Repeat Customers` Doesn't Match

This is the most complex formula in the model so far (row context →
filter context transition via `CALCULATE` inside `FILTER`). If it
returns an unexpected number:
- Confirm you're filtering `VALUES(customers[customer_id])`, not
  `ALL(customers)` or `customers` directly — using the whole table
  instead of `VALUES()` can change behavior when the measure is later
  used inside a filtered visual.
- Confirm the `> 1` threshold is strictly greater than, not `>= 1`
  (which would count every customer, including one-time ones) — this
  mirrors the identical edge case already tested in Python
  (`test_repeat_customer_threshold_is_strictly_greater_than_one` in
  `python/tests/test_calculate_kpis.py`).

## Update the Measure Catalog

Once all 7 measures are built and validated, update
`docs/powerbi/measure_catalog.md`'s Derived Measures status column
from 📋 Planned to ✅ Validated.

## What's Next

With all 12 core measures validated, **Step 8 is functionally
complete** — the data model and full measure library both exist and
match the known-correct values from Steps 6–7. The two dynamic title
measures in `measure_catalog.md` are deferred to **Step 9**, since
they're page-specific artifacts built alongside the pages that
display them, rather than standalone KPIs. Step 9 will also need the
**theme JSON** (`docs/visualization_guidelines.md`'s palette applied
project-wide) — let me know when you're ready to move there.
