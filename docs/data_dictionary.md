# Data Dictionary — GlobalMart Sales Analytics Database

Schema: `globalmart` (PostgreSQL). See [`erd.md`](architecture/erd.md)
for the visual diagram this document describes in detail.

---

## `customers`

| Column | Type | Nullable | Description |
|---|---|---|---|
| `customer_id` | VARCHAR(20) | No (PK) | Source system's customer code. Verified as a clean natural key — maps 1:1 to name/segment across all 51,290 order rows. |
| `customer_name` | VARCHAR(100) | No | Full customer name. |
| `segment` | VARCHAR(20) | No | One of `Consumer`, `Corporate`, `Home Office` — the customer's business category. |

---

## `products`

| Column | Type | Nullable | Description |
|---|---|---|---|
| `product_key` | SERIAL | No (PK) | Surrogate key. Required because `product_id` is reused across genuinely different products in the source data (8.56% of rows — see `data_quality_report.md`, Finding 9). |
| `product_id` | VARCHAR(30) | No | Source system product code. **Not unique on its own** — see `uq_product_id_name` constraint. |
| `category` | VARCHAR(30) | No | One of `Furniture`, `Office Supplies`, `Technology`. Verified stable per `product_id`. |
| `sub_category` | VARCHAR(30) | No | 17 possible values (e.g. `Chairs`, `Phones`, `Storage`). Also stable per `product_id`. |
| `product_name` | VARCHAR(200) | No | Full product description. **Can differ for the same `product_id`** — this is a genuine source data quirk, not a pipeline bug. |

---

## `regions`

| Column | Type | Nullable | Description |
|---|---|---|---|
| `region_key` | SERIAL | No (PK) | Surrogate key over the 5-column geography composite. |
| `country` | VARCHAR(60) | No | 147 distinct countries in the source data. |
| `state` | VARCHAR(60) | No | State/province. |
| `city` | VARCHAR(60) | No | City. |
| `region` | VARCHAR(30) | No | 13 distinct sub-market regions (e.g. `Western US`, `Southeastern Asia`). |
| `market` | VARCHAR(10) | No | One of `APAC`, `Africa`, `Canada`, `EMEA`, `EU`, `LATAM`, `US` — the top-level geographic grouping. |

> **Note:** `country` does NOT uniquely determine `region`/`market` in
> this table. Two countries (Austria, Mongolia) legitimately have two
> different valid combinations in the real data — see
> `data_quality_report.md`, Finding 10. Don't assume you can look up
> "the" region for a country without also checking which rows exist.

---

## `orders` (fact table)

| Column | Type | Nullable | Description |
|---|---|---|---|
| `order_line_id` | INTEGER | No (PK) | One row per order **line item** (source `Row ID`). An `order_id` can span multiple line items. |
| `order_id` | VARCHAR(30) | No | Groups line items into a single customer order. Use this (not `order_line_id`) for order-level metrics like Average Order Value. |
| `order_date` | DATE | No | Date the order was placed. |
| `ship_date` | DATE | No | Date the order shipped. Always ≥ `order_date` (enforced by constraint). |
| `ship_mode` | VARCHAR(20) | No | One of `First Class`, `Same Day`, `Second Class`, `Standard Class`. |
| `customer_id` | VARCHAR(20) | No (FK) | References `customers.customer_id`. |
| `product_key` | INTEGER | No (FK) | References `products.product_key` (the surrogate key, not `product_id` directly). |
| `region_key` | INTEGER | No (FK) | References `regions.region_key`. |
| `postal_code` | VARCHAR(10) | Yes | 80.51% null — legitimately missing for most non-US orders (Finding 1). Not imputed. |
| `sales` | NUMERIC(12,2) | No | Revenue for this line item. Always > 0. |
| `quantity` | INTEGER | No | Units sold in this line item. Always > 0. |
| `discount` | NUMERIC(4,3) | No | Discount applied, as a proportion (0 to 1, e.g. 0.15 = 15% off). |
| `profit` | NUMERIC(12,2) | No | Profit for this line item. **Can be negative** — loss-making lines are real, not errors. |
| `shipping_cost` | NUMERIC(10,2) | No | Cost to ship this line item. Always ≥ 0. |
| `order_priority` | VARCHAR(10) | No | One of `Critical`, `High`, `Medium`, `Low`. |

---

## Business KPI formulas this schema supports (previewed — full detail in Step 7)

- **Revenue** = `SUM(sales)`
- **Profit Margin** = `SUM(profit) / SUM(sales)`
- **Average Order Value** = `SUM(sales) / COUNT(DISTINCT order_id)` — note the `DISTINCT`, since the fact table grain is line items, not orders
- **Customer Lifetime Value** = `SUM(sales)` per `customer_id` over their full order history
- **Repeat Customer Rate** = `customers with COUNT(DISTINCT order_id) > 1` ÷ total customers
