# Entity-Relationship Diagram — GlobalMart Sales Analytics

This diagram renders automatically on GitHub (Mermaid support is
built into GitHub's markdown viewer — no extra tool needed).

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    PRODUCTS ||--o{ ORDERS : "sold in"
    REGIONS ||--o{ ORDERS : "shipped to"

    CUSTOMERS {
        varchar customer_id PK
        varchar customer_name
        varchar segment
    }

    PRODUCTS {
        serial product_key PK
        varchar product_id
        varchar category
        varchar sub_category
        varchar product_name
    }

    REGIONS {
        serial region_key PK
        varchar country
        varchar state
        varchar city
        varchar region
        varchar market
    }

    ORDERS {
        int order_line_id PK
        varchar order_id
        date order_date
        date ship_date
        varchar ship_mode
        varchar customer_id FK
        int product_key FK
        int region_key FK
        varchar postal_code
        numeric sales
        int quantity
        numeric discount
        numeric profit
        numeric shipping_cost
        varchar order_priority
    }
```

## Design notes (why it looks like this)

**This is a star schema**, not a fully normalized transactional
schema — `orders` is the fact table, and `customers`, `products`, and
`regions` are dimension tables around it. This is a deliberate choice
for an **analytics** database (as opposed to an OLTP system that
processes live transactions): star schemas are optimized for the
kind of aggregate, GROUP BY-heavy queries this project runs, and
they're exactly the structure Power BI expects for building an
efficient data model with DAX measures (Steps 8–9).

**Two surrogate keys exist for reasons proven by data, not
convention:**
- `products.product_key` — because `product_id` alone is reused
  across genuinely different products in the source data (8.56% of
  rows affected — see `docs/data_quality_report.md`, Finding 9).
- `regions.region_key` — because the natural key is a 5-column
  composite (`country, state, city, region, market`), and because we
  deliberately do NOT assume `country` determines `region`/`market`
  uniquely (Finding 10: Austria and Mongolia each have two valid
  combinations in the real data).

**One natural key was kept deliberately:** `customers.customer_id`,
because it was verified (not assumed) to map 1:1 to `customer_name`
and `segment` with zero violations across all 51,290 rows.

**Grain of the fact table:** one row per **order line item**, matching
the source data exactly — an `order_id` can span multiple
`order_line_id` rows if the order contains multiple products. This
matters for KPIs: Average Order Value must aggregate to the
`order_id` level, not just count fact table rows (this is handled
explicitly in the KPI queries in Step 6/7, not silently assumed).
