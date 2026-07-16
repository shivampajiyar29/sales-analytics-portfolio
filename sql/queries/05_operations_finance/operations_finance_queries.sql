-- =============================================================================
-- Stakeholder: Operations / Finance
-- File: operations_finance_queries.sql
--
-- Business context: what does shipping cost us relative to revenue, and what
-- are our core financial trend metrics?
-- =============================================================================

SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- FIN-01: Average Order Value, overall and by year
-- Business Question: What is our AOV, and is it trending up or down?
-- -----------------------------------------------------------------------------
SELECT
    EXTRACT(YEAR FROM order_date)::int AS order_year,
    COUNT(DISTINCT order_id) AS order_count,
    ROUND((SUM(sales) / COUNT(DISTINCT order_id))::numeric, 2) AS avg_order_value
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY order_year;


-- -----------------------------------------------------------------------------
-- FIN-02: Shipping cost efficiency by market
-- Business Question: Which markets have the highest shipping cost burden
-- relative to revenue -- where should logistics negotiate better rates?
-- -----------------------------------------------------------------------------
SELECT
    r.market,
    ROUND(SUM(o.shipping_cost)::numeric, 2) AS total_shipping_cost,
    ROUND(SUM(o.sales)::numeric, 2)         AS revenue,
    ROUND((SUM(o.shipping_cost) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS shipping_pct_of_revenue,
    ROUND((SUM(o.shipping_cost) / COUNT(DISTINCT o.order_id))::numeric, 2) AS avg_shipping_cost_per_order
FROM orders o
JOIN regions r ON o.region_key = r.region_key
GROUP BY r.market
ORDER BY shipping_pct_of_revenue DESC;


-- -----------------------------------------------------------------------------
-- FIN-03: Monthly revenue trend with a 3-month moving average
-- Business Question: Smooth out month-to-month noise -- what's the
-- underlying revenue trend?
-- Uses AVG() OVER (a window frame) to compute a moving average without a
-- self-join or application-side calculation.
-- -----------------------------------------------------------------------------
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::date AS month_start,
        SUM(sales) AS revenue
    FROM orders
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT
    month_start,
    ROUND(revenue::numeric, 2) AS revenue,
    ROUND(
        AVG(revenue) OVER (ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)::numeric, 2
    ) AS moving_avg_3mo
FROM monthly_revenue
ORDER BY month_start;


-- -----------------------------------------------------------------------------
-- FIN-04: Estimated cost of discounting (revenue given up)
-- Business Question: Roughly how much revenue are we "giving away" via
-- discounts, in dollar terms, by year?
-- Note: the source data does not include a pre-discount list price
-- separately, so this estimates foregone revenue as
-- (sales / (1 - discount)) - sales, i.e. backing into what full price
-- would have been. This is disclosed as an estimate, not presented as an
-- exact reported figure.
-- -----------------------------------------------------------------------------
SELECT
    EXTRACT(YEAR FROM order_date)::int AS order_year,
    ROUND(SUM(sales)::numeric, 2) AS actual_revenue,
    ROUND(SUM(CASE WHEN discount > 0 THEN sales / (1 - discount) - sales ELSE 0 END)::numeric, 2)
        AS estimated_revenue_given_up_to_discounts
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY order_year;


-- -----------------------------------------------------------------------------
-- FIN-05: Ship mode usage distribution vs. order priority
-- Business Question: Are we using expedited shipping appropriately -- do
-- Critical-priority orders actually use faster shipping modes?
-- -----------------------------------------------------------------------------
SELECT
    order_priority,
    ship_mode,
    COUNT(*) AS line_items,
    ROUND((COUNT(*)::numeric / SUM(COUNT(*)) OVER (PARTITION BY order_priority) * 100), 2) AS pct_within_priority
FROM orders
GROUP BY order_priority, ship_mode
ORDER BY
    CASE order_priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4 END,
    pct_within_priority DESC;


-- -----------------------------------------------------------------------------
-- FIN-06: Quarterly profit margin trend (finance-focused view of EXEC-04)
-- Business Question: Is our profit margin (not just revenue) improving or
-- eroding over time?
-- -----------------------------------------------------------------------------
SELECT
    DATE_TRUNC('quarter', order_date)::date AS quarter_start,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS profit_margin_pct
FROM orders
GROUP BY DATE_TRUNC('quarter', order_date)
ORDER BY quarter_start;
