-- =============================================================================
-- Stakeholder: CEO / Executive Team
-- File: executive_queries.sql
--
-- Business context (see docs/business_scenario.md): leadership has no single
-- source of truth for overall performance. These queries answer: "Are we
-- growing? What's our margin trend? Which markets/categories drive the
-- business?"
-- =============================================================================

SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- EXEC-01: Company-wide performance snapshot
-- Business Question: What are our headline numbers -- total revenue, total
-- profit, overall profit margin, order count, and average order value?
-- -----------------------------------------------------------------------------
SELECT
    COUNT(DISTINCT order_id)                                    AS total_orders,
    ROUND(SUM(sales)::numeric, 2)                                AS total_revenue,
    ROUND(SUM(profit)::numeric, 2)                               AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS profit_margin_pct,
    ROUND((SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0))::numeric, 2) AS avg_order_value
FROM orders;


-- -----------------------------------------------------------------------------
-- EXEC-02: Year-over-Year revenue growth
-- Business Question: How has our revenue grown (or shrunk) year over year?
-- Uses the LAG() window function to compare each year to the prior year
-- without a self-join.
-- -----------------------------------------------------------------------------
WITH yearly_revenue AS (
    SELECT
        EXTRACT(YEAR FROM order_date)::int AS order_year,
        SUM(sales) AS revenue
    FROM orders
    GROUP BY EXTRACT(YEAR FROM order_date)
)
SELECT
    order_year,
    ROUND(revenue::numeric, 2) AS revenue,
    ROUND(LAG(revenue) OVER (ORDER BY order_year)::numeric, 2) AS prior_year_revenue,
    ROUND(
        ((revenue - LAG(revenue) OVER (ORDER BY order_year))
         / NULLIF(LAG(revenue) OVER (ORDER BY order_year), 0) * 100)::numeric, 2
    ) AS yoy_growth_pct
FROM yearly_revenue
ORDER BY order_year;


-- -----------------------------------------------------------------------------
-- EXEC-03: Revenue and profit by product category, by year
-- Business Question: Which product categories are driving growth or decline,
-- and has that changed over time?
-- -----------------------------------------------------------------------------
SELECT
    EXTRACT(YEAR FROM o.order_date)::int AS order_year,
    p.category,
    ROUND(SUM(o.sales)::numeric, 2)  AS revenue,
    ROUND(SUM(o.profit)::numeric, 2) AS profit,
    ROUND((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS profit_margin_pct
FROM orders o
JOIN products p ON o.product_key = p.product_key
GROUP BY EXTRACT(YEAR FROM o.order_date), p.category
ORDER BY order_year, revenue DESC;


-- -----------------------------------------------------------------------------
-- EXEC-04: Quarterly revenue trend
-- Business Question: What does our revenue look like on a quarterly basis --
-- are there seasonal patterns leadership should know about?
-- -----------------------------------------------------------------------------
SELECT
    DATE_TRUNC('quarter', order_date)::date AS quarter_start,
    ROUND(SUM(sales)::numeric, 2)  AS revenue,
    ROUND(SUM(profit)::numeric, 2) AS profit
FROM orders
GROUP BY DATE_TRUNC('quarter', order_date)
ORDER BY quarter_start;


-- -----------------------------------------------------------------------------
-- EXEC-05: Best and worst performing sub-categories by profit margin
-- Business Question: Which 5 sub-categories are most profitable, and which 5
-- are least profitable (or losing money)?
-- Uses RANK() twice via a CTE to get both ends of the distribution in one
-- query.
-- -----------------------------------------------------------------------------
WITH subcat_margin AS (
    SELECT
        p.sub_category,
        ROUND(SUM(o.sales)::numeric, 2)  AS revenue,
        ROUND(SUM(o.profit)::numeric, 2) AS profit,
        ROUND((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS profit_margin_pct
    FROM orders o
    JOIN products p ON o.product_key = p.product_key
    GROUP BY p.sub_category
),
ranked AS (
    SELECT *,
        RANK() OVER (ORDER BY profit_margin_pct DESC) AS best_rank,
        RANK() OVER (ORDER BY profit_margin_pct ASC)  AS worst_rank
    FROM subcat_margin
)
SELECT sub_category, revenue, profit, profit_margin_pct,
       CASE WHEN best_rank <= 5 THEN 'Top 5' ELSE 'Bottom 5' END AS performance_group
FROM ranked
WHERE best_rank <= 5 OR worst_rank <= 5
ORDER BY profit_margin_pct DESC;


-- -----------------------------------------------------------------------------
-- EXEC-06: Each market's contribution to total company revenue
-- Business Question: Which markets matter most to the business, as a
-- percentage of total revenue (not just an absolute number)?
-- Uses a scalar subquery for the company-wide total.
-- -----------------------------------------------------------------------------
SELECT
    r.market,
    ROUND(SUM(o.sales)::numeric, 2) AS market_revenue,
    ROUND((SUM(o.sales) / (SELECT SUM(sales) FROM orders) * 100)::numeric, 2) AS pct_of_total_revenue
FROM orders o
JOIN regions r ON o.region_key = r.region_key
GROUP BY r.market
ORDER BY market_revenue DESC;
