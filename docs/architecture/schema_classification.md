# Schema Design Classification — Normalized, Star Schema, or Hybrid?

This is a common interview question for this project, so it deserves
a precise answer rather than a loose one: **this is a hybrid design —
a star-schema topology built from individually normalized dimension
tables.** Here's exactly what that means and why.

## The topology is a star schema

One fact table (`orders`) sits at the center, surrounded by three
dimension tables (`customers`, `products`, `regions`) that it
references by foreign key. There's no snowflaking (dimensions are not
further broken into sub-dimension tables — e.g. `regions` is one flat
table, not `countries` → `states` → `cities` as three separate linked
tables). This shape is deliberate: it's the standard topology for
**analytical** workloads (as opposed to **transactional** ones), and
it's exactly what Power BI's data model (Steps 8–9) expects for
building efficient DAX measures.

## The dimension tables themselves ARE normalized

Within each dimension table, every non-key attribute depends only on
that table's own key, with no repeating groups and no attribute that
depends on another non-key attribute:

- `customers`: `customer_name` and `segment` depend only on
  `customer_id`. No redundant repeated customer data appears anywhere
  else in the schema (the fact table stores only `customer_id`, not
  the name or segment again).
- `products`: `category`, `sub_category`, `product_name` depend only
  on `product_key`. This required a surrogate key specifically
  *because* `product_id` alone failed this test in the real data (see
  Finding 9) — using it as the key would have meant two different
  products sharing one identity, a normalization violation.
- `regions`: all five geography attributes depend only on
  `region_key`. Same story as products — a surrogate key was required
  because the natural composite key didn't behave predictably in the
  real data (Finding 10).

By this measure, the dimension tables satisfy the core intent of
**Third Normal Form (3NF)**: no transitive dependencies, no repeated
attribute groups, no update anomalies where changing one customer's
name requires touching multiple rows.

## Where this is NOT a pure OLTP/3NF design

A strict transactional (OLTP) schema for this same business domain
would likely go further:
- Split `regions` into a `countries` table, a `states` table (FK to
  country), and a `cities` table (FK to state) — true snowflaking, to
  eliminate any redundancy in how country/state names repeat across
  rows.
- Model `segment` as its own small lookup table with an FK, instead
  of a `CHECK` constraint directly on `customers`.
- Potentially separate `market` from `region` into their own
  hierarchy table, if market/region were guaranteed to have a clean
  1:1 relationship (which Finding 10 proved it doesn't, in this data).

We deliberately did **not** go this far, for a specific reason: those
further splits add JOIN overhead on every query with no analytical
benefit for this project's actual usage pattern (BI dashboards and
aggregate SQL queries, not a live order-entry application processing
individual transactional writes). Kimball-style dimensional modeling
(the star schema approach) is the standard, industry-recognized
choice for exactly this situation — a data warehouse / analytics
layer, not a live OLTP system.

## How to answer this in an interview, precisely

> "It's a hybrid: a star-schema topology — one fact table, three
> dimension tables, no snowflaking — because this is an analytics
> database, and that shape minimizes JOIN complexity for the
> aggregate queries and BI tool it needs to support. But within that
> shape, each dimension table is itself properly normalized — I
> actually tested the functional dependencies in the real data before
> deciding whether a natural key was safe to use, and used a
> surrogate key wherever it wasn't. So it's not normalized *instead
> of* star schema, or star schema *instead of* normalized — it's both,
> applied at the right layer."
