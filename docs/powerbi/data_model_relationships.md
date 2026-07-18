# Data Model Relationships

Formal documentation of every relationship in the Power BI model
built in Step 8, Part 1. This is the Power BI-specific counterpart to
[`docs/architecture/erd.md`](../architecture/erd.md) — the underlying
star schema is the same, but this document also covers `DateTable`,
which exists only inside Power BI (it isn't part of the PostgreSQL
schema), and documents cardinality/cross-filter settings that have no
SQL equivalent at all.

## Relationship Diagram

```mermaid
erDiagram
    customers ||--o{ orders : "customer_id (1:*)"
    products ||--o{ orders : "product_key (1:*)"
    regions ||--o{ orders : "region_key (1:*)"
    DateTable ||--o{ orders : "Date -> order_date (1:*)"
```

## Relationship Table

| From (many side) | To (one side) | Cardinality | Cross-Filter Direction | Active? |
|---|---|---|---|---|
| `orders[customer_id]` | `customers[customer_id]` | Many-to-one | Single | Yes |
| `orders[product_key]` | `products[product_key]` | Many-to-one | Single | Yes |
| `orders[region_key]` | `regions[region_key]` | Many-to-one | Single | Yes |
| `orders[order_date]` | `DateTable[Date]` | Many-to-one | Single | Yes |

## Why Every Relationship Is Many-to-One, Never Many-to-Many

Each dimension table's join key (`customer_id`, `product_key`,
`region_key`, `Date`) is a verified **unique** key on the "one" side —
`customers.customer_id` is a clean natural key (Step 4), and
`products.product_key` / `regions.region_key` are surrogate keys
specifically introduced *because* their natural key alternatives
weren't unique (Findings 9 and 10 in `data_quality_report.md`). A
many-to-many relationship would only be necessary if the "one" side
weren't actually unique — since it is, by design, every relationship
here is the simpler, faster, more predictable many-to-one shape.

## Why Every Cross-Filter Direction Is "Single," Never "Both"

A **single-direction** relationship means filtering a dimension table
(e.g., selecting a region) filters `orders`, but filtering `orders`
does **not** automatically filter back the other way to affect
`customers`/`products`/`regions` independently of what's already
joined through `orders`. This is the correct, default, and
performance-safe choice for a star schema — a "Both" (bidirectional)
relationship should only be introduced deliberately to solve a
specific cross-filtering requirement, and doing so by default is a
well-known cause of ambiguous filter propagation and degraded
performance in larger models. None of this project's requirements
(see `docs/dashboard_requirements.md`) call for bidirectional
filtering, so "Single" is used everywhere.

## Why `DateTable` Is a Calculated Table, Not a 5th Imported Table

Unlike `customers`/`products`/`regions`/`orders`, `DateTable` has no
corresponding PostgreSQL table — it's generated inside Power BI via
DAX's `CALENDAR()` function (see `powerbi/power_query/date_table.dax`)
specifically to span the real date range the data covers
(2011-01-01 to 2014-12-31, confirmed in
`docs/data_quality_report.md`). This is the standard Power BI pattern
for enabling time-intelligence functions (`SAMEPERIODLASTYEAR`,
`DATESYTD`, etc.) — those functions require a contiguous,
explicitly-marked date table, and will not work correctly against
`orders[order_date]` directly even though that column contains valid
dates (see `docs/metric_dependencies.md` for the full explanation).

## What Is Deliberately NOT a Relationship

There is no relationship between `products` and `regions`, or between
`customers` and `regions` — both would be meaningless (a product
isn't "in" a region; only an *order* connects a product to a region,
through the fact table). This is worth stating explicitly: a common
data-modeling mistake is over-connecting dimension tables to each
other instead of letting the fact table be the sole hub — a genuine
star schema has dimensions relating only to the fact table, never to
each other directly.
