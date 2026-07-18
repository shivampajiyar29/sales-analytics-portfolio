# Power BI Model Best Practices

A checklist of modeling hygiene decisions applied to this project —
the kind of detail that separates "I made some charts" from "I built
a maintainable semantic model" in an interview conversation.

## 1. Hide Technical Columns From Report View

The following columns must be **hidden** from the Fields pane (right
side panel a report author sees) once the model is built, since they
exist only to support relationships or backend logic and would
otherwise clutter every field list and confuse anyone building a
visual:

| Table | Column(s) to Hide | Why |
|---|---|---|
| `orders` | `product_key`, `region_key` | Surrogate keys — meaningless to a report viewer, only used for the relationship itself |
| `orders` | `order_line_id` | Internal grain identifier, not a business-meaningful field |
| `products` | `product_key` | Same reasoning — the surrogate key itself is never displayed, only `product_name`/`category`/`sub_category` are |
| `regions` | `region_key` | Same reasoning |

**What stays visible:** `customer_id` remains visible, since it's a
verified clean natural key (Step 4) that could plausibly be shown in
a detail table, unlike the surrogate keys above which have no
business meaning outside the relationship itself.

## 2. Never Use Raw Columns Directly in a Visual — Always Use Measures

Dragging `orders[sales]` directly into a Card visual creates an
**implicit measure** (Power BI silently wraps it in `Sum()`). This
project's rule: every numeric value shown anywhere in the report must
be an explicit, named measure from `docs/powerbi/measure_catalog.md`
— never a raw column. This is called out specifically in
`docs/dax_validation.md`'s "Common DAX-Specific Failure Modes"
because implicit measures can look correct by coincidence in a simple
Card, then behave unpredictably once combined with filters or more
complex visuals.

## 3. Data Categorization for Geographic Fields

`regions[country]` should be set to **Data Category: Country** (in
the Modeling tab, with the column selected) — this is what enables
Power BI's filled map visual (planned for the Regional Analysis page,
per `dashboard_mapping.md`) to correctly geocode country names rather
than treating them as arbitrary text.

## 4. Custom Sort Order for Non-Alphabetical Categories

Two fields need an explicit **"Sort by Column"** setting, since their
natural business order isn't alphabetical:

- `DateTable[MonthName]` → sort by `DateTable[MonthNum]` (so "January"
  sorts before "February," not after "December" alphabetically)
- `orders[order_priority]` → requires a small bridge/mapping (e.g., a
  calculated column assigning Critical=1, High=2, Medium=3, Low=4)
  sorted by that numeric column, mirroring the exact same custom sort
  logic already implemented in SQL (`SALES-04`'s
  `ORDER BY CASE order_priority WHEN 'Critical' THEN 1 ...`) — the
  same business requirement, solved with the equivalent tool-specific
  technique in each layer.

## 5. Format Strings Are Set Once, on the Measure — Never Per-Visual

Every measure in `measure_catalog.md` has its format string
(`$#,##0.00`, `0.00%`, etc.) defined as a property of the measure
itself, not applied ad hoc in each visual's formatting pane. This
means a currency measure displays as currency **everywhere** it's
used across all 7 dashboard pages automatically, rather than relying
on every report author remembering to format it correctly each time
it's dropped into a new visual — the DAX equivalent of defining a
column's type once in the database schema (Step 4) instead of
re-casting it in every SQL query.

## 6. Avoid Calculated Columns Where a Measure Would Do

The model has exactly one calculated column that isn't a relationship
key: `discount_bracket` (added in Power Query, not DAX, since it's
needed as a slicer/axis field — see `powerbi/power_query/orders.pq`).
Every other business logic (margin, growth, rates) is a **measure**,
not a calculated column, because calculated columns are computed once
at refresh time and stored in the model (increasing file size and
refresh time), while measures compute on-the-fly in the current
filter context — the right tool for anything that needs to respond
to slicers/filters dynamically, which is true of every KPI in this
project.

## 7. No Bidirectional Relationships by Default

Covered in detail in `docs/powerbi/data_model_relationships.md` — all
four relationships use single-direction cross-filtering. This is
listed here too because it's as much a modeling-hygiene principle as
it is a specific relationship decision: bidirectional relationships
should be the exception introduced to solve a specific, identified
problem, never the default.

## 8. One Model, Reused Across All 7 Pages

There is exactly one data model (4 imported tables + `DateTable`) and
one measure catalog, shared across all 7 planned dashboard pages
(Step 9) — no page introduces its own separate mini-model or
duplicate measure with slightly different logic. This is what makes
`docs/dax_validation.md`'s validation checklist meaningful: validating
`Total Revenue` once means every page that uses it is validated by
extension, rather than needing to re-verify the same logic
independently on each page.
