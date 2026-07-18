# DAX Validation Checklist

Extends `docs/validation_report.md`'s SQL-vs-Python cross-validation
into a **three-way check**: once each DAX measure is built in Power
BI Desktop (a manual step — see the environment note in
`docs/dashboard_requirements.md`), it must be checked against these
same known-correct values before being considered validated.

**How to use this document:** add each measure to a Card visual with
no filters applied (company-wide, unfiltered view), read the
displayed value, and compare against the "Known Correct Value"
column below. A mismatch means: stop, don't add more measures on top
of a wrong one — go to `docs/data_lineage.md` and check each pipeline
stage in order, since two real bugs already occurred in this
project's history at exactly this kind of "value doesn't match"
moment (see `data_quality_report.md` Finding 2, `etl_documentation.md`'s
quote-escaping bug).

## Validation Checklist

| # | Measure | DAX (from `metric_dependencies.md`) | Known Correct Value | Source | Checked? |
|---|---|---|---|---|---|
| 1 | `Total Revenue` | `SUM(orders[sales])` | **$12,642,507.25** | EXEC-01 / `company_snapshot()` | ☐ |
| 2 | `Total Profit` | `SUM(orders[profit])` | **$1,467,456.55** | EXEC-01 / `company_snapshot()` | ☐ |
| 3 | `Profit Margin %` | `DIVIDE([Total Profit],[Total Revenue])` | **11.61%** | EXEC-01 / `company_snapshot()` | ☐ |
| 4 | `Distinct Order Count` | `DISTINCTCOUNT(orders[order_id])` | **25,035** | EXEC-01 / `company_snapshot()` | ☐ |
| 5 | `Average Order Value` | `DIVIDE([Total Revenue],[Distinct Order Count])` | **$504.99** | EXEC-01 / `company_snapshot()` | ☐ |
| 6 | `YoY Revenue Growth %` (2012) | `DIVIDE([Total Revenue]-[Prior Year Revenue],[Prior Year Revenue])` | **+18.50%** | EXEC-02 / `yoy_growth()` | ☐ |
| 7 | `YoY Revenue Growth %` (2013) | *(same, filtered to 2013)* | **+27.20%** | EXEC-02 / `yoy_growth()` | ☐ |
| 8 | `YoY Revenue Growth %` (2014) | *(same, filtered to 2014)* | **+26.25%** | EXEC-02 / `yoy_growth()` | ☐ |
| 9 | `YoY Revenue Growth %` (2011) | *(same, filtered to 2011)* | **BLANK** (not 0%) | EXEC-02 / `yoy_growth()` | ☐ |
| 10 | Top CLV customer, by name | Table visual, `customer_name` on rows, `[Total Revenue]` as the value | **Tom Ashbrook, $40,488.09** | CUSTOMER-01 / `customer_lifetime_value()` | ☐ |
| 11 | `Total Customers` | `DISTINCTCOUNT(customers[customer_id])` | **1,590** | CUSTOMER-02 / `repeat_customer_rate()` | ☐ |
| 12 | `Repeat Customer Rate %` | `DIVIDE([Repeat Customers],[Total Customers])` | **99.37%** | CUSTOMER-02 / `repeat_customer_rate()` | ☐ |
| 13 | `Estimated Discount Cost` (2014) | `SUMX(FILTER(...))`, filtered to 2014 | **~$793,211** | FIN-04 / `estimated_discount_cost()` | ☐ |
| 14 | Tables sub-category margin | `[Profit Margin %]`, filtered to `sub_category = "Tables"` | **−8.46%** | EXEC-05 / SALES-01 | ☐ |
| 15 | 30%+ discount bracket margin | `[Profit Margin %]`, filtered via a discount-bucketing calculated column | **−51.27%** | SALES-02 | ☐ |

## Tolerance for Rounding Differences

A difference of **±$0.01** on dollar figures or **±0.01 percentage
points** on percentages is expected and acceptable — it reflects
ordinary floating-point rounding differences between PostgreSQL's
`NUMERIC` type, Python's `float`, and DAX's internal number handling,
not a bug. A difference **larger** than that tolerance is a real
discrepancy requiring investigation via `data_lineage.md`.

## Common DAX-Specific Failure Modes to Check First

If a measure doesn't match, before assuming the DAX formula itself is
wrong, check these DAX-specific causes (none of which have SQL/Python
equivalents, so they're not covered in `validation_report.md`):

1. **Wrong relationship direction/cardinality** between `orders` and
   a dimension table (e.g., a many-to-many relationship accidentally
   created instead of many-to-one) — silently produces inflated
   totals.
2. **Implicit vs. explicit measures** — dragging a raw column
   (`orders[sales]`) directly into a visual creates an *implicit*
   measure that defaults to `Sum`, which can look correct by
   coincidence but won't behave correctly once filters/context
   transition get more complex. Every measure in this project should
   be an explicit, named measure (per `metric_dependencies.md`), never
   a raw column dragged directly into a visual.
3. **Row context vs. filter context confusion** — a measure like
   `Customer Lifetime Value` relies on the *visual's* filter context
   (e.g., a table grouped by customer) rather than trying to
   recreate that grouping inside the DAX formula itself; using it in
   the wrong visual type (e.g., a Card with no customer grouping)
   would return the company-wide total instead, which is a modeling
   misunderstanding, not a formula bug.
4. **Date table not marked as a Date table**, or not marked
   contiguous — breaks `SAMEPERIODLASTYEAR` and other time
   intelligence silently, often returning `BLANK()` everywhere
   instead of an error.

## Sign-Off

This checklist is considered complete only when all 15 rows are
checked against a real Power BI Desktop build — this document itself
does not constitute validation on its own; it's the specification for
validation still to be performed once the `.pbix` file exists.
