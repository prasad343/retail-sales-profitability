USE retail_portfolio;
-- Advanced queries: CTEs, window functions, subqueries, self-comparison. Requires MySQL 8.0+.

-- name: yoy_monthly_growth
-- Same-month sales compared with the previous year (LAG over 12 months).
WITH monthly AS (
    SELECT month, ROUND(SUM(sales), 2) AS sales FROM retail_orders GROUP BY month
)
SELECT month, sales,
       LAG(sales, 12) OVER (ORDER BY month) AS sales_prior_year,
       ROUND(100 * (sales - LAG(sales, 12) OVER (ORDER BY month))
             / NULLIF(LAG(sales, 12) OVER (ORDER BY month), 0), 2) AS yoy_growth_pct
FROM monthly
ORDER BY month;

-- name: running_profit_and_moving_average
WITH monthly AS (
    SELECT month, SUM(sales) AS sales, SUM(profit) AS profit FROM retail_orders GROUP BY month
)
SELECT month,
       ROUND(profit, 2) AS profit,
       ROUND(SUM(profit) OVER (ORDER BY month), 2) AS cumulative_profit,
       ROUND(AVG(sales) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS sales_3m_moving_avg
FROM monthly
ORDER BY month;

-- name: category_share_of_sales
SELECT category,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(100 * SUM(sales) / SUM(SUM(sales)) OVER (), 2) AS sales_share_pct,
       ROUND(100 * SUM(profit) / SUM(SUM(profit)) OVER (), 2) AS profit_share_pct
FROM retail_orders
GROUP BY category
ORDER BY sales DESC;

-- name: top_products_per_category
WITH ranked AS (
    SELECT category, product, ROUND(SUM(profit), 2) AS profit,
           DENSE_RANK() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rank_in_category
    FROM retail_orders
    GROUP BY category, product
)
SELECT category, product, profit, rank_in_category
FROM ranked
WHERE rank_in_category <= 2
ORDER BY category, rank_in_category;

-- name: product_profit_ranking
SELECT product, ROUND(SUM(sales), 2) AS sales, ROUND(SUM(profit), 2) AS profit,
       RANK() OVER (ORDER BY SUM(profit) DESC) AS profit_rank
FROM retail_orders
GROUP BY product
ORDER BY profit_rank
;

-- name: products_below_average_margin
-- Subquery: products whose margin is below the overall company margin.
SELECT product, ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM retail_orders
GROUP BY product
HAVING SUM(profit) / SUM(sales) < (SELECT SUM(profit) / SUM(sales) FROM retail_orders)
ORDER BY margin_pct;

-- name: discount_by_product_loss_lines
-- Which product + discount-band combinations lose money? (CTE + conditional aggregation)
WITH banded AS (
    SELECT product,
           CASE WHEN discount >= 0.20 THEN '20%+' WHEN discount >= 0.10 THEN '10-19%' ELSE '0-9%' END AS band,
           sales, profit
    FROM retail_orders
)
SELECT product, band, COUNT(*) AS line_count,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM banded
GROUP BY product, band
HAVING SUM(profit) < 0
ORDER BY profit;

-- name: top_10_customers_by_sales
SELECT customer_id, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROW_NUMBER() OVER (ORDER BY SUM(sales) DESC) AS sales_rank
FROM retail_orders
GROUP BY customer_id
ORDER BY sales_rank
LIMIT 10;

-- name: peak_season_vs_rest
-- Nov-Dec (peak season) compared to Jan-Oct.
SELECT CASE WHEN MONTH(order_date) IN (11, 12) THEN 'Nov-Dec' ELSE 'Jan-Oct' END AS season,
       COUNT(DISTINCT month) AS months,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(sales) / COUNT(DISTINCT month), 2) AS avg_monthly_sales,
       ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM retail_orders
GROUP BY season
ORDER BY season;
