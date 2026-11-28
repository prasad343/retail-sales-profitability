-- Retail Sales & Profitability | MySQL 8 schema
-- Run from the repository root:  mysql --local-infile=1 -u <user> -p < sql/01_create_schema.sql
DROP DATABASE IF EXISTS retail_portfolio;
CREATE DATABASE retail_portfolio CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE retail_portfolio;

CREATE TABLE retail_orders (
    line_id      VARCHAR(12)   NOT NULL,
    order_id     VARCHAR(10)   NOT NULL,
    order_date   DATE          NOT NULL,
    month        CHAR(7)       NOT NULL,          -- YYYY-MM
    customer_id  VARCHAR(10)   NOT NULL,
    region       VARCHAR(20)   NOT NULL,
    category     VARCHAR(30)   NOT NULL,
    product      VARCHAR(40)   NOT NULL,
    quantity     INT           NOT NULL,
    discount     DECIMAL(4,2)  NOT NULL,          -- fraction of list price (0.10 = 10%)
    sales        DECIMAL(12,2) NOT NULL,          -- net sales after discount (USD)
    cost         DECIMAL(12,2) NOT NULL,          -- cost of goods (USD)
    profit       DECIMAL(12,2) NOT NULL,          -- sales - cost (USD)
    PRIMARY KEY (line_id),
    INDEX idx_order_id (order_id),
    INDEX idx_order_date (order_date),
    INDEX idx_category_product (category, product),
    INDEX idx_region (region),
    CONSTRAINT chk_quantity CHECK (quantity > 0),
    CONSTRAINT chk_discount CHECK (discount >= 0 AND discount <= 1)
) ENGINE=InnoDB;
