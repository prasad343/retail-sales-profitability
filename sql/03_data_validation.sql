USE retail_portfolio;

-- name: validation_checks
-- Every check should return failed_rows = 0.
SELECT 'row_count_is_2569' AS check_name, ABS(COUNT(*) - 2569) AS failed_rows FROM retail_orders
UNION ALL SELECT 'duplicate_line_id', COUNT(*) - COUNT(DISTINCT line_id) FROM retail_orders
UNION ALL SELECT 'null_or_blank_region_category_product',
       SUM(region = '' OR category = '' OR product = '') FROM retail_orders
UNION ALL SELECT 'month_not_matching_order_date',
       SUM(month <> DATE_FORMAT(order_date, '%Y-%m')) FROM retail_orders
UNION ALL SELECT 'profit_not_equal_sales_minus_cost',
       SUM(ABS(sales - cost - profit) > 0.011) FROM retail_orders
UNION ALL SELECT 'non_positive_quantity_or_sales', SUM(quantity <= 0 OR sales <= 0) FROM retail_orders
UNION ALL SELECT 'discount_outside_0_to_1', SUM(discount < 0 OR discount > 1) FROM retail_orders
UNION ALL SELECT 'orders_with_multiple_regions', COUNT(*) FROM (
       SELECT order_id FROM retail_orders GROUP BY order_id HAVING COUNT(DISTINCT region) > 1) x
UNION ALL SELECT 'dates_outside_2024_2025',
       SUM(order_date < '2024-01-01' OR order_date > '2025-12-31') FROM retail_orders;

-- name: row_profile
SELECT COUNT(*) AS order_lines, COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT customer_id) AS customers, MIN(order_date) AS first_date, MAX(order_date) AS last_date
FROM retail_orders;
