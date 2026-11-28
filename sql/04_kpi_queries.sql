USE retail_portfolio;
-- Beginner and intermediate business KPI queries (one named block per query).

-- name: kpi_summary
SELECT COUNT(*)                                     AS order_lines,
       COUNT(DISTINCT order_id)                     AS orders,
       SUM(quantity)                                AS units,
       ROUND(SUM(sales), 2)                         AS sales,
       ROUND(SUM(profit), 2)                        AS profit,
       ROUND(100 * SUM(profit) / NULLIF(SUM(sales), 0), 2) AS margin_pct,
       ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2)     AS avg_order_value
FROM retail_orders;

-- name: category_performance
SELECT category,
       ROUND(SUM(sales), 2)  AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100 * SUM(profit) / NULLIF(SUM(sales), 0), 2) AS margin_pct
FROM retail_orders
GROUP BY category
ORDER BY sales DESC;

-- name: region_performance
SELECT region,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2)     AS sales,
       ROUND(SUM(profit), 2)    AS profit,
       ROUND(100 * SUM(profit) / NULLIF(SUM(sales), 0), 2) AS margin_pct
FROM retail_orders
GROUP BY region
ORDER BY profit DESC;

-- name: monthly_trend
SELECT month,
       ROUND(SUM(sales), 2)  AS sales,
       ROUND(SUM(profit), 2) AS profit
FROM retail_orders
GROUP BY month
ORDER BY month;

-- name: yearly_summary
SELECT YEAR(order_date) AS year,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales), 2)  AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
FROM retail_orders
GROUP BY YEAR(order_date)
ORDER BY year;

-- name: product_performance
SELECT product, category,
       ROUND(SUM(sales), 2)  AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100 * SUM(profit) / NULLIF(SUM(sales), 0), 2) AS margin_pct,
       SUM(profit < 0)       AS loss_lines
FROM retail_orders
GROUP BY product, category
ORDER BY profit DESC;

-- name: discount_impact
SELECT CASE WHEN discount >= 0.20 THEN '20%+'
            WHEN discount >= 0.10 THEN '10-19%'
            ELSE '0-9%' END AS discount_band,
       COUNT(*)              AS line_count,
       ROUND(SUM(sales), 2)  AS sales,
       ROUND(SUM(profit), 2) AS profit,
       ROUND(100 * SUM(profit) / NULLIF(SUM(sales), 0), 2) AS margin_pct,
       ROUND(100 * AVG(profit < 0), 2) AS loss_line_pct
FROM retail_orders
GROUP BY discount_band
ORDER BY discount_band;

-- name: loss_making_products
-- Products ranked by number and value of loss-making order lines.
SELECT product, category,
       SUM(profit < 0)                                 AS loss_lines,
       COUNT(*)                                        AS total_lines,
       ROUND(100 * AVG(profit < 0), 2)                 AS loss_line_pct,
       ROUND(SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END), 2) AS total_loss_value
FROM retail_orders
GROUP BY product, category
HAVING SUM(profit < 0) > 0
ORDER BY total_loss_value;

-- name: region_category_matrix
SELECT r.region, r.category, r.sales, r.profit, r.margin_pct
FROM (SELECT region, category, ROUND(SUM(sales), 2) AS sales, ROUND(SUM(profit), 2) AS profit,
             ROUND(100 * SUM(profit) / SUM(sales), 2) AS margin_pct
      FROM retail_orders GROUP BY region, category) r
ORDER BY r.region, r.profit DESC;
