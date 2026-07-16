-- =============================================================================
-- Stakeholder: Regional Sales Managers
-- File: regional_queries.sql
--
-- Business context: how does my region compare to others, and who are my
-- top customers/cities?
-- =============================================================================

SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- REGIONAL-01: Revenue and profit ranked by region within market
-- Business Question: How does each region rank within its market by revenue?
-- Uses DENSE_RANK() partitioned by market, so ranking restarts for each market
-- rather than ranking all regions globally.
-- -----------------------------------------------------------------------------
WITH region_perf AS (
    SELECT
        r.market,
        r.region,
        ROUND(SUM(o.sales)::numeric, 2)  AS revenue,
        ROUND(SUM(o.profit)::numeric, 2) AS profit
    FROM orders o
    JOIN regions r ON o.region_key = r.region_key
    GROUP BY r.market, r.region
)
SELECT
    market, region, revenue, profit,
    DENSE_RANK() OVER (PARTITION BY market ORDER BY revenue DESC) AS rank_within_market
FROM region_perf
ORDER BY market, rank_within_market;


-- -----------------------------------------------------------------------------
-- REGIONAL-02: Year-over-Year growth by region
-- Business Question: Which regions are growing fastest, and which are
-- declining?
-- Uses LAG() partitioned by region, so each region's growth is compared only
-- to its OWN prior year, not mixed with other regions.
--
-- NOTE on a real bug found while building this query: an earlier version
-- applied "WHERE order_year = 2014" in the SAME query as the LAG() window
-- function. That's wrong -- WHERE filters rows BEFORE window functions
-- execute, so filtering down to only 2014 rows left LAG() with no 2013 row
-- to look back to, and every result came back NULL. Fixed by computing
-- growth across ALL years in an inner CTE first, then filtering to the
-- most recent year in an outer query -- filtering must happen AFTER the
-- window function, not in the same scope as it.
-- -----------------------------------------------------------------------------
WITH region_yearly AS (
    SELECT
        r.region,
        EXTRACT(YEAR FROM o.order_date)::int AS order_year,
        SUM(o.sales) AS revenue
    FROM orders o
    JOIN regions r ON o.region_key = r.region_key
    GROUP BY r.region, EXTRACT(YEAR FROM o.order_date)
),
region_growth AS (
    SELECT
        region, order_year, revenue,
        ROUND(
            ((revenue - LAG(revenue) OVER (PARTITION BY region ORDER BY order_year))
             / NULLIF(LAG(revenue) OVER (PARTITION BY region ORDER BY order_year), 0) * 100)::numeric, 2
        ) AS yoy_growth_pct
    FROM region_yearly
)
SELECT region, order_year, ROUND(revenue::numeric, 2) AS revenue, yoy_growth_pct
FROM region_growth
WHERE order_year = 2014  -- filtering happens AFTER LAG() has already run over all years
ORDER BY yoy_growth_pct DESC NULLS LAST;


-- -----------------------------------------------------------------------------
-- REGIONAL-03: Top customer per region (by revenue)
-- Business Question: Who is the single highest-revenue customer in each
-- region -- who should regional managers be personally relationship-managing?
-- Uses ROW_NUMBER() partitioned by region to pick exactly one (the top) row
-- per region, which RANK()/DENSE_RANK() would not guarantee if there were
-- ties.
-- -----------------------------------------------------------------------------
WITH customer_region_revenue AS (
    SELECT
        r.region,
        c.customer_name,
        SUM(o.sales) AS revenue,
        ROW_NUMBER() OVER (PARTITION BY r.region ORDER BY SUM(o.sales) DESC) AS rn
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN regions r ON o.region_key = r.region_key
    GROUP BY r.region, c.customer_name
)
SELECT region, customer_name, ROUND(revenue::numeric, 2) AS revenue
FROM customer_region_revenue
WHERE rn = 1
ORDER BY revenue DESC;


-- -----------------------------------------------------------------------------
-- REGIONAL-04: Top 10 cities by revenue
-- Business Question: Beyond region-level views, which specific cities are
-- our biggest revenue concentrations?
-- -----------------------------------------------------------------------------
SELECT
    r.city, r.state, r.country,
    ROUND(SUM(o.sales)::numeric, 2) AS revenue,
    COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN regions r ON o.region_key = r.region_key
GROUP BY r.city, r.state, r.country
ORDER BY revenue DESC
LIMIT 10;


-- -----------------------------------------------------------------------------
-- REGIONAL-05: Region profit margin vs. company-wide average
-- Business Question: Which regions are below the company's overall profit
-- margin, and by how much?
-- Uses a scalar subquery to compare each region to a single company-wide
-- benchmark value.
-- -----------------------------------------------------------------------------
SELECT
    r.region,
    ROUND((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS region_margin_pct,
    (SELECT ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) FROM orders) AS company_margin_pct,
    ROUND(
        ((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)
         - (SELECT SUM(profit) / NULLIF(SUM(sales), 0) * 100 FROM orders))::numeric, 2
    ) AS margin_diff_vs_company
FROM orders o
JOIN regions r ON o.region_key = r.region_key
GROUP BY r.region
ORDER BY margin_diff_vs_company;


-- -----------------------------------------------------------------------------
-- REGIONAL-06: Each region's revenue share within its own market
-- Business Question: Within a given market (e.g. APAC), how concentrated is
-- revenue in one or two regions vs. spread evenly?
-- Uses SUM() OVER (PARTITION BY market) -- a window aggregate -- to compute
-- each region's share of ITS market's total, in the same query as the
-- region-level total.
-- -----------------------------------------------------------------------------
SELECT
    r.market,
    r.region,
    ROUND(SUM(o.sales)::numeric, 2) AS region_revenue,
    ROUND((SUM(o.sales) / SUM(SUM(o.sales)) OVER (PARTITION BY r.market) * 100)::numeric, 2) AS pct_of_market
FROM orders o
JOIN regions r ON o.region_key = r.region_key
GROUP BY r.market, r.region
ORDER BY r.market, pct_of_market DESC;
