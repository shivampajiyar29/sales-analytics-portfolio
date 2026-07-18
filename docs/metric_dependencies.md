# Metric Dependencies

Maps how the planned DAX measures depend on each other. This matters
because a core DAX best practice is **measures should reference other
measures, not repeat raw column aggregations** — it's more
maintainable (fix a formula once, every dependent measure inherits
the fix) and it's exactly the kind of architecture decision worth
explaining in an interview.

## Dependency Graph

```mermaid
flowchart TD
    A["orders[sales]<br/>(raw column)"] --> B["Total Revenue<br/>= SUM(orders[sales])"]
    C["orders[profit]<br/>(raw column)"] --> D["Total Profit<br/>= SUM(orders[profit])"]
    B --> E["Profit Margin %<br/>= DIVIDE([Total Profit], [Total Revenue])"]
    D --> E
    B --> F["Average Order Value<br/>= DIVIDE([Total Revenue], [Distinct Order Count])"]
    G["orders[order_id]<br/>(raw column)"] --> H["Distinct Order Count<br/>= DISTINCTCOUNT(orders[order_id])"]
    H --> F
    B --> I["YoY Revenue Growth %<br/>= DIVIDE([Total Revenue] - [Prior Year Revenue], [Prior Year Revenue])"]
    B --> J["Prior Year Revenue<br/>= CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Date'[Date]))"]
    J --> I
    K["customers[customer_id]<br/>(raw column)"] --> L["Total Customers<br/>= DISTINCTCOUNT(customers[customer_id])"]
    H --> M["Orders per Customer<br/>= [Distinct Order Count] / [Total Customers]"]
    L --> M
    B --> N["Customer Lifetime Value<br/>= [Total Revenue] (in customer row context)"]
    O["Repeat Customers<br/>= COUNTROWS(FILTER(...,COUNTX(...)>1))"] --> P["Repeat Customer Rate %<br/>= DIVIDE([Repeat Customers], [Total Customers])"]
    L --> P
    D --> Q["Estimated Discount Cost<br/>= SUMX(FILTER(orders, discount>0), sales/(1-discount)-sales)"]
```

## Base Measures (aggregate a raw column directly, no other measure references)

| Measure | DAX | Grain |
|---|---|---|
| `Total Revenue` | `SUM(orders[sales])` | Any filter context |
| `Total Profit` | `SUM(orders[profit])` | Any filter context |
| `Distinct Order Count` | `DISTINCTCOUNT(orders[order_id])` | Any filter context — critical, since the fact table's grain is line items, not orders (see `kpi_dictionary.md`) |
| `Total Customers` | `DISTINCTCOUNT(customers[customer_id])` | Any filter context |
| `Estimated Discount Cost` | `SUMX(FILTER(orders, orders[discount] > 0), orders[sales]/(1-orders[discount]) - orders[sales])` | Row-by-row calculation, then summed — cannot be expressed as a simple `SUM()` since the formula is non-linear per row |

## Derived Measures (reference other measures — never re-aggregate raw columns directly)

| Measure | DAX | Depends On |
|---|---|---|
| `Profit Margin %` | `DIVIDE([Total Profit], [Total Revenue])` | `Total Profit`, `Total Revenue` |
| `Average Order Value` | `DIVIDE([Total Revenue], [Distinct Order Count])` | `Total Revenue`, `Distinct Order Count` |
| `Prior Year Revenue` | `CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Date'[Date]))` | `Total Revenue` (evaluated in a shifted time context) |
| `YoY Revenue Growth %` | `DIVIDE([Total Revenue] - [Prior Year Revenue], [Prior Year Revenue])` | `Total Revenue`, `Prior Year Revenue` |
| `Orders per Customer` | `DIVIDE([Distinct Order Count], [Total Customers])` | `Distinct Order Count`, `Total Customers` |
| `Repeat Customer Rate %` | `DIVIDE([Repeat Customers], [Total Customers])` | `Repeat Customers` (a base measure using `FILTER`), `Total Customers` |

## Why `DIVIDE()`, Not the `/` Operator

Every ratio measure above uses DAX's `DIVIDE()` function rather than
a plain `/` division. `DIVIDE(numerator, denominator)` returns
`BLANK()` on a divide-by-zero instead of throwing an error that could
break an entire visual — this is the DAX equivalent of the `NULLIF`
guard used throughout the SQL queries in Step 6 (e.g., `NULLIF(SUM(sales), 0)`)
and the explicit zero-checks in the Python KPI functions (Step 7).
**The same defensive principle is applied identically at all three
layers of this project.**

## Why Time Intelligence Needs a Dedicated Date Table

`SAMEPERIODLASTYEAR()` and other DAX time-intelligence functions
require a **contiguous, marked-as-date-table** Date dimension —
they will not work correctly against `orders[order_date]` directly,
even though that column contains valid dates. This is a Power
BI/DAX-specific requirement not present in the SQL layer (where
`LAG() OVER (ORDER BY order_year)` worked directly against grouped
data, per `EXEC-02`) — a genuine architectural difference between the
two tools worth understanding, not just memorizing as a rule.

## Context Transition Risk (a known DAX pitfall to avoid)

`Customer Lifetime Value` is deliberately defined as simply
`[Total Revenue]` evaluated inside a row/visual context that already
filters to one customer (e.g., a table visual with `customer_name` on
rows) — **not** as a measure that tries to force row-by-row iteration
with `SUMX` unnecessarily. Reaching for `SUMX` when a simple measure
in the right visual context would do is a common DAX
over-engineering mistake, and it's called out here specifically so
the eventual `.pbix` build follows the simpler, correct approach.
