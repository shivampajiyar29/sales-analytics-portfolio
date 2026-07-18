# Step 8, Part 1: Data Model Build Guide

Follow this exactly in Power BI Desktop. Do not proceed to Part 2
(base DAX measures) until every item in the Validation Checklist at
the bottom passes.

## Prerequisites

- PostgreSQL running with the `sales_analytics` database loaded (Steps 4–5 complete — run `python python/scripts/load_to_postgres.py` if you haven't recently)
- Power BI Desktop installed (free) with the PostgreSQL connector — if prompted, install the Npgsql-based connector Power BI offers on first use

## Build Steps

1. **Get Data → PostgreSQL database.** Server: `localhost`. Database: `sales_analytics`. Use **Import** mode (not DirectQuery) — see `docs/data_refresh.md` for why.
2. In the Navigator window, do **not** just check the boxes and click Load — instead click **Transform Data** to enter Power Query Editor first.
3. For each of the 4 tables, create a new blank query, open the **Advanced Editor**, and paste in the corresponding script from `powerbi/power_query/`:
   - `customers.pq` → name the query `customers`
   - `products.pq` → name the query `products`
   - `regions.pq` → name the query `regions`
   - `orders.pq` → name the query `orders`
4. Click **Close & Apply**.
5. Go to the **Modeling** tab → **New Table** → paste in `powerbi/power_query/date_table.dax`'s expression (everything before the comment block explaining the two manual steps).
6. **Mark `DateTable` as a Date table**: right-click `DateTable` in the Fields pane (or Model view) → "Mark as date table" → confirm `Date` is selected as the date column.
7. Go to **Model view** and create these 4 relationships (drag from the "many" side to the "one" side):
   - `orders[customer_id]` → `customers[customer_id]`
   - `orders[product_key]` → `products[product_key]`
   - `orders[region_key]` → `regions[region_key]`
   - `orders[order_date]` → `DateTable[Date]`
8. For each relationship, confirm in the relationship properties: **Cardinality = Many to one (*:1)**, **Cross filter direction = Single**. Do not use "Both" for any of these four relationships — see `docs/metric_dependencies.md` for why a bidirectional relationship here would risk inflated totals.

## Validation Checklist (complete before Part 2)

| Check | Expected Value | Where to Check |
|---|---|---|
| `customers` row count | 1,590 | Click the table in Fields pane, check row count in the bottom-left status bar, or add a temporary Card visual with `COUNTROWS(customers)` |
| `products` row count | 10,768 | Same method |
| `regions` row count | 3,819 | Same method |
| `orders` row count | 51,290 | Same method |
| `DateTable` row count | 1,461 (4 years, including 2012 and 2014's leap-year considerations — 365+366+365+365) | Same method |
| All 4 relationships show `1` and `*` correctly in Model view | — | Visual inspection in Model view |
| `DateTable` shows a calendar icon in the Fields pane | — | Confirms "Mark as Date table" succeeded |

If any row count doesn't match: **do not proceed.** Check
`docs/data_lineage.md` in order — most likely cause is PostgreSQL not
being fully loaded (re-run Step 5's `load_to_postgres.py` and confirm
its own validation gate passed) rather than anything Power BI-specific
at this stage, since no DAX logic exists yet to introduce a new bug.

## What's Next

Once every checklist item passes, move to **Step 8, Part 2: Base DAX
Measures** — the 5 base measures from `docs/metric_dependencies.md`
(`Total Revenue`, `Total Profit`, `Distinct Order Count`,
`Total Customers`, `Estimated Discount Cost`), validated against rows
1, 2, 4, 11, and 13 of `docs/dax_validation.md`'s checklist.
