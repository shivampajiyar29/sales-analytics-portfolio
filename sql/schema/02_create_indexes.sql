-- =============================================================================
-- 02_create_indexes.sql
--
-- Purpose: Add indexes to support the query patterns we know this project
-- needs (Step 6's 30+ business queries, plus Power BI's interactive
-- filtering/drill-through in Steps 8-9).
--
-- Why indexes are a SEPARATE script from table creation: in a real
-- pipeline, you often bulk-load data BEFORE adding indexes (indexing
-- during a large INSERT is much slower than indexing after). Keeping
-- them separate also makes it easy to reason about "what is this index
-- for" independently of the table structure itself.
--
-- Run with:
--   psql -U postgres -d sales_analytics -f sql/schema/02_create_indexes.sql
-- =============================================================================

SET search_path TO globalmart;

-- Foreign key columns are NOT automatically indexed by PostgreSQL (unlike
-- some other databases) -- so every FK here gets an explicit index to
-- keep JOINs fast, since Step 6's queries will join orders to all three
-- dimension tables constantly.
CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_product_key ON orders(product_key);
CREATE INDEX IF NOT EXISTS idx_orders_region_key ON orders(region_key);

-- order_date is the single most-filtered/grouped column for this project:
-- almost every KPI (YoY growth, monthly trend, quarterly comparison) and
-- every Power BI page filters or groups by it.
CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date);

-- order_id (not order_line_id) is used to group line items back into
-- whole orders for order-level metrics like Average Order Value.
CREATE INDEX IF NOT EXISTS idx_orders_order_id ON orders(order_id);

-- Category/sub_category are filtered constantly in product analysis --
-- a composite index supports "WHERE category = X AND sub_category = Y"
-- and "WHERE category = X" patterns both, since category is the
-- leading column.
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category, sub_category);

-- Market/region are the primary geographic drill-down path in the
-- regional analysis dashboard page.
CREATE INDEX IF NOT EXISTS idx_regions_market_region ON regions(market, region);
