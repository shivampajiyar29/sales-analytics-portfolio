-- =============================================================================
-- 01_create_tables.sql
--
-- Purpose: Create the normalized schema for the GlobalMart sales analytics
-- database: customers, products, regions (dimensions) and orders (fact table).
--
-- Design basis: every key decision below is justified by evidence gathered
-- in docs/data_quality_report.md (Findings 9 and 10 specifically). This
-- script should be read alongside that document, not in isolation.
--
-- Run with:
--   psql -U postgres -d sales_analytics -f sql/schema/01_create_tables.sql
-- =============================================================================

-- Use a dedicated schema (not "public") so this project's objects are
-- clearly namespaced -- good practice in any real database that might
-- host multiple projects/teams.
CREATE SCHEMA IF NOT EXISTS globalmart;
SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- Table: customers
-- Grain: one row per unique customer.
-- Key choice: customer_id is used directly as the primary key (not a
-- surrogate) because data_quality_report.md confirmed customer_id maps
-- 1:1 to customer_name and segment with ZERO violations across all
-- 51,290 order rows -- it's a clean, reliable natural key.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers (
    customer_id     VARCHAR(20)   PRIMARY KEY,
    customer_name   VARCHAR(100)  NOT NULL,
    segment         VARCHAR(20)   NOT NULL
        CHECK (segment IN ('Consumer', 'Corporate', 'Home Office'))
);

COMMENT ON TABLE customers IS
    'Dimension table: one row per unique customer. customer_id verified as a clean natural key (data_quality_report.md).';

-- -----------------------------------------------------------------------------
-- Table: products
-- Grain: one row per unique (product_id, product_name) combination.
-- Key choice: a SURROGATE key (product_key) is required here because
-- Finding 9 proved product_id is reused across 457 genuinely different
-- products (8.56% of rows). Using product_id alone as a primary key
-- would force us to silently drop or overwrite real product_name data.
-- category/sub_category ARE stable per product_id (0 violations), so
-- they're modeled as attributes here without issue.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS products (
    product_key     SERIAL        PRIMARY KEY,
    product_id      VARCHAR(30)   NOT NULL,
    category        VARCHAR(30)   NOT NULL
        CHECK (category IN ('Furniture', 'Office Supplies', 'Technology')),
    sub_category    VARCHAR(30)   NOT NULL,
    product_name    VARCHAR(200)  NOT NULL,
    CONSTRAINT uq_product_id_name UNIQUE (product_id, product_name)
);

COMMENT ON TABLE products IS
    'Dimension table: one row per (product_id, product_name). Surrogate key used because product_id is reused across distinct products in the source data (data_quality_report.md, Finding 9).';
COMMENT ON COLUMN products.product_id IS
    'Source system product code. NOT unique on its own -- see uq_product_id_name constraint and Finding 9.';

-- -----------------------------------------------------------------------------
-- Table: regions
-- Grain: one row per unique (country, state, city, region, market)
-- combination -- i.e. the full observed geography combination, not an
-- assumed hierarchy.
-- Key choice: a SURROGATE key (region_key) is used because the natural
-- key is a 5-column composite, which is impractical as a foreign key
-- elsewhere. We deliberately do NOT assume country -> region is a 1:1
-- functional dependency: Finding 10 proved Austria and Mongolia each
-- have TWO valid (region, market) combinations in the real data. This
-- table preserves that reality rather than silently "fixing" it.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS regions (
    region_key      SERIAL        PRIMARY KEY,
    country         VARCHAR(60)   NOT NULL,
    state           VARCHAR(60)   NOT NULL,
    city            VARCHAR(60)   NOT NULL,
    region          VARCHAR(30)   NOT NULL,
    market          VARCHAR(10)   NOT NULL
        CHECK (market IN ('APAC', 'Africa', 'Canada', 'EMEA', 'EU', 'LATAM', 'US')),
    CONSTRAINT uq_geography UNIQUE (country, state, city, region, market)
);

COMMENT ON TABLE regions IS
    'Dimension table: one row per observed (country, state, city, region, market) combination. Does not assume country determines region/market uniquely -- see data_quality_report.md, Finding 10.';

-- -----------------------------------------------------------------------------
-- Table: orders
-- Grain: one row per ORDER LINE ITEM (matches the source data's grain --
-- an order can span multiple rows if it contains multiple products).
-- Key choice: row_id from the source data is a verified unique key
-- (data_quality_report.md, Finding 3 -- 0 duplicates) and is used
-- directly as order_line_id.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    order_line_id   INTEGER       PRIMARY KEY,
    order_id        VARCHAR(30)   NOT NULL,
    order_date      DATE          NOT NULL,
    ship_date       DATE          NOT NULL,
    ship_mode       VARCHAR(20)   NOT NULL
        CHECK (ship_mode IN ('First Class', 'Same Day', 'Second Class', 'Standard Class')),
    customer_id     VARCHAR(20)   NOT NULL REFERENCES customers(customer_id),
    product_key     INTEGER       NOT NULL REFERENCES products(product_key),
    region_key      INTEGER       NOT NULL REFERENCES regions(region_key),
    postal_code     VARCHAR(10),  -- nullable: 80.51% missing legitimately (Finding 1)
    sales           NUMERIC(12,2) NOT NULL CHECK (sales > 0),
    quantity        INTEGER       NOT NULL CHECK (quantity > 0),
    discount        NUMERIC(4,3)  NOT NULL CHECK (discount BETWEEN 0 AND 1),
    profit          NUMERIC(12,2) NOT NULL,  -- legitimately negative (loss-making lines)
    shipping_cost   NUMERIC(10,2) NOT NULL CHECK (shipping_cost >= 0),
    order_priority  VARCHAR(10)   NOT NULL
        CHECK (order_priority IN ('Critical', 'High', 'Medium', 'Low')),
    CONSTRAINT chk_ship_after_order CHECK (ship_date >= order_date)
);

COMMENT ON TABLE orders IS
    'Fact table: one row per order line item. Grain matches source data exactly -- an order_id can span multiple rows.';
COMMENT ON COLUMN orders.profit IS
    'Can be legitimately negative (loss-making line item) -- not an error. See data_quality_report.md.';
