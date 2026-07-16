-- =============================================================================
-- Stakeholder: Marketing / Customer Team
-- File: customer_queries.sql
--
-- Business context: who are our most valuable customers, and what's our
-- repeat purchase rate?
-- =============================================================================

SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- CUSTOMER-01: Top 20 customers by lifetime value (CLV)
-- Business Question: Who are our highest-lifetime-value customers, across
-- their entire order history?
-- -----------------------------------------------------------------------------
SELECT
    c.customer_name,
    c.segment,
    COUNT(DISTINCT o.order_id)      AS total_orders,
    ROUND(SUM(o.sales)::numeric, 2) AS lifetime_value,
    ROUND((SUM(o.sales) / COUNT(DISTINCT o.order_id))::numeric, 2) AS avg_order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.customer_name, c.segment
ORDER BY lifetime_value DESC
LIMIT 20;


-- -----------------------------------------------------------------------------
-- CUSTOMER-02: Repeat customer rate
-- Business Question: What percentage of our customers have ordered more than
-- once? A single number leadership can track quarter to quarter.
-- Uses a CTE + CASE to classify each customer, then aggregates that
-- classification into a single rate.
-- -----------------------------------------------------------------------------
WITH customer_order_counts AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count,
        CASE WHEN COUNT(DISTINCT order_id) > 1 THEN 'Repeat' ELSE 'One-Time' END AS customer_type
    FROM orders
    GROUP BY customer_id
)
SELECT
    customer_type,
    COUNT(*) AS customer_count,
    ROUND((COUNT(*)::numeric / (SELECT COUNT(*) FROM customer_order_counts) * 100), 2) AS pct_of_customers
FROM customer_order_counts
GROUP BY customer_type;


-- -----------------------------------------------------------------------------
-- CUSTOMER-03: Customer segment performance comparison
-- Business Question: Which segment (Consumer / Corporate / Home Office) is
-- most valuable, by revenue, profit, and order volume?
-- -----------------------------------------------------------------------------
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)   AS customer_count,
    COUNT(DISTINCT o.order_id)      AS total_orders,
    ROUND(SUM(o.sales)::numeric, 2) AS revenue,
    ROUND((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS profit_margin_pct,
    ROUND((SUM(o.sales) / COUNT(DISTINCT o.order_id))::numeric, 2) AS avg_order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY revenue DESC;


-- -----------------------------------------------------------------------------
-- CUSTOMER-04: Customer purchase frequency distribution
-- Business Question: How many customers order once, a few times, or many
-- times? Are we mostly a one-and-done business, or do customers come back
-- repeatedly?
-- Uses CASE to bucket a count into a readable distribution.
-- -----------------------------------------------------------------------------
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN order_count = 1 THEN '1 order'
        WHEN order_count BETWEEN 2 AND 5 THEN '2-5 orders'
        WHEN order_count BETWEEN 6 AND 10 THEN '6-10 orders'
        ELSE '11+ orders'
    END AS frequency_bucket,
    COUNT(*) AS customer_count
FROM customer_orders
GROUP BY frequency_bucket
ORDER BY MIN(order_count);


-- -----------------------------------------------------------------------------
-- CUSTOMER-05: High-revenue customers with disproportionately low profit
-- Business Question: Are there "big spender" customers who look valuable by
-- revenue but are actually low-margin (e.g. due to heavy discounting) --
-- worth a different account strategy than pure revenue ranking suggests?
-- Uses a CTE + window function (PERCENT_RANK) to find customers in the top
-- 10% by revenue but bottom 50% by margin.
-- -----------------------------------------------------------------------------
WITH customer_metrics AS (
    SELECT
        c.customer_name,
        SUM(o.sales)  AS revenue,
        SUM(o.profit) AS profit,
        (SUM(o.profit) / NULLIF(SUM(o.sales), 0)) AS margin,
        PERCENT_RANK() OVER (ORDER BY SUM(o.sales) DESC) AS revenue_percentile,
        PERCENT_RANK() OVER (ORDER BY (SUM(o.profit) / NULLIF(SUM(o.sales), 0)) DESC) AS margin_percentile
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.customer_name
)
SELECT
    customer_name,
    ROUND(revenue::numeric, 2) AS revenue,
    ROUND(profit::numeric, 2)  AS profit,
    ROUND((margin * 100)::numeric, 2) AS margin_pct
FROM customer_metrics
WHERE revenue_percentile <= 0.10   -- top 10% by revenue
  AND margin_percentile >= 0.50    -- bottom 50% by margin
ORDER BY revenue DESC
LIMIT 10;


-- -----------------------------------------------------------------------------
-- CUSTOMER-06: Average order value by segment and year
-- Business Question: Is average order value growing over time, and does that
-- trend differ by customer segment?
-- -----------------------------------------------------------------------------
SELECT
    c.segment,
    EXTRACT(YEAR FROM o.order_date)::int AS order_year,
    ROUND((SUM(o.sales) / COUNT(DISTINCT o.order_id))::numeric, 2) AS avg_order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.segment, EXTRACT(YEAR FROM o.order_date)
ORDER BY c.segment, order_year;
