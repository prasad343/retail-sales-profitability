-- Loads the CLEANED csv. Run from the repository root so the relative path resolves:
--   mysql --local-infile=1 -u <user> -p retail_portfolio < sql/02_import_data.sql
-- (python/03_run_sql_mysql.py does all of this for you.)
USE retail_portfolio;
TRUNCATE TABLE retail_orders;

LOAD DATA LOCAL INFILE 'data/cleaned/retail_orders_clean.csv'
INTO TABLE retail_orders
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(line_id, order_id, order_date, month, customer_id, region, category, product,
 quantity, discount, sales, cost, profit);
