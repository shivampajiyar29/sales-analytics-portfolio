-- =============================================================================
-- Stakeholder: VP of Sales
-- File: sales_queries.sql
--
-- Business context: which products/categories underperform, and where are we
-- losing money on discounting?
-- =============================================================================

SET search_path TO globalmart;

-- -----------------------------------------------------------------------------
-- SALES-01: Sub-categories with a negative profit margin
-- Business Question: Which sub-categories are actively losing money, not just
-- underperforming?
-- -----------------------------------------------------------------------------
SELECT
    p.category,
    p.sub_category,
    ROUND(SUM(o.sales)::numeric, 2)  AS revenue,
    ROUND(SUM(o.profit)::numeric, 2) AS profit,
    ROUND((SUM(o.profit) / NULLIF(SUM(o.sales), 0) * 100)::numeric, 2) AS profit_margin_pct
FROM orders o
JOIN products p ON o.product_key = p.product_key
GROUP BY p.category, p.sub_category
HAVING SUM(o.profit) < 0
ORDER BY profit_margin_pct;


-- -----------------------------------------------------------------------------
-- SALES-02: Discount level vs. profit margin
-- Business Question: Are steeper discounts actually correlated with lower
-- profitability, and by how much?
-- Uses CASE to bucket a continuous variable (discount) into readable ranges.
-- -----------------------------------------------------------------------------
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.10 THEN '1-10%'
        WHEN discount <= 0.20 THEN '11-20%'
        WHEN discount <= 0.30 THEN '21-30%'
        ELSE '30%+'
    END AS discount_bracket,
    COUNT(*) AS line_items,
    ROUND(SUM(sales)::numeric, 2)  AS revenue,
    ROUND(SUM(profit)::numeric, 2) AS profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS profit_margin_pct
FROM orders
GROUP BY discount_bracket
ORDER BY MIN(discount);


-- -----------------------------------------------------------------------------
-- SALES-03: Sales and profitability by shipping mode
-- Business Question: Does how we ship orders relate to profitability
-- (e.g. is Same Day shipping eating margin via shipping cost)?
-- -----------------------------------------------------------------------------
SELECT
    ship_mode,
    COUNT(*) AS line_items,
    ROUND(SUM(sales)::numeric, 2)         AS revenue,
    ROUND(SUM(shipping_cost)::numeric, 2) AS total_shipping_cost,
    ROUND((SUM(shipping_cost) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS shipping_cost_pct_of_revenue
FROM orders
GROUP BY ship_mode
ORDER BY revenue DESC;


-- -----------------------------------------------------------------------------
-- SALES-04: Order priority vs. profit margin
-- Business Question: Do "Critical" priority orders behave differently
-- (e.g. rushed, discounted more) than "Low" priority ones?
-- -----------------------------------------------------------------------------
SELECT
    order_priority,
    COUNT(DISTINCT order_id) AS order_count,
    ROUND(AVG(discount)::numeric, 3) AS avg_discount,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) AS profit_margin_pct
FROM orders
GROUP BY order_priority
ORDER BY
    CASE order_priority
        WHEN 'Critical' THEN 1 WHEN 'High' THEN 2
        WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4
    END;


-- -----------------------------------------------------------------------------
-- SALES-05: Top 10 products by total profit
-- Business Question: Which individual products should we be actively
-- promoting/restocking because they're our biggest profit drivers?
-- Uses RANK() as a window function over aggregated product-level profit.
-- -----------------------------------------------------------------------------
WITH product_profit AS (
    SELECT
        p.product_name,
        p.category,
        ROUND(SUM(o.profit)::numeric, 2) AS total_profit,
        ROUND(SUM(o.sales)::numeric, 2)  AS total_revenue
    FROM orders o
    JOIN products p ON o.product_key = p.product_key
    GROUP BY p.product_name, p.category
)
SELECT
    RANK() OVER (ORDER BY total_profit DESC) AS profit_rank,
    product_name, category, total_revenue, total_profit
FROM product_profit
ORDER BY total_profit DESC
LIMIT 10;


-- -----------------------------------------------------------------------------
-- SALES-06: Products that are loss-making despite high sales volume
-- Business Question: Are there "hidden" problem products -- ones that LOOK
-- successful by revenue but are actually losing money?
-- Uses a subquery to compute the company-wide average sales per product,
-- then flags products above that average with a negative profit.
-- -----------------------------------------------------------------------------
WITH product_summary AS (
    SELECT
        p.product_name,
        p.category,
        SUM(o.sales)  AS total_sales,
        SUM(o.profit) AS total_profit
    FROM orders o
    JOIN products p ON o.product_key = p.product_key
    GROUP BY p.product_name, p.category
)
SELECT
    product_name, category,
    ROUND(total_sales::numeric, 2)  AS total_sales,
    ROUND(total_profit::numeric, 2) AS total_profit
FROM product_summary
WHERE total_profit < 0
  AND total_sales > (SELECT AVG(total_sales) FROM product_summary)
ORDER BY total_profit ASC
LIMIT 10;
