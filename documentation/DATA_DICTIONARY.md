# Data Dictionary

## Source and license
The dataset is **synthetic**. It is produced by `python/01_generate_data.py` with a fixed random seed (20261126) and describes a **fictional** retailer. It is not real business data and must not be presented as such. License: CC0 1.0 (public domain). Code: MIT.

Files
- `data/raw/retail_orders_raw.csv`: 2,604 rows, intentionally messy (see below).
- `data/cleaned/retail_orders_clean.csv`: 2,569 rows, output of `python/02_clean_data.py`.

## Columns (cleaned file)
| Column | Type | Meaning | Example |
| --- | --- | --- | --- |
| line_id | text | Unique order line key, e.g. L0001-1 (order number - line number). Primary key. | L0113-1 |
| order_id | text | Order number. One order has 1 to 3 lines. | O0113 |
| order_date | date | Date the order was placed (2024-01-01 to 2025-12-31). | 2025-01-18 |
| month | text | Year-month of order_date (YYYY-MM). Derived. | 2025-01 |
| customer_id | text | Fictional customer identifier (650 customers). | C0626 |
| region | text | Sales region: Central, East, South, West. One region per order. | South |
| category | text | Product category: Furniture, Office Supplies, Technology. | Furniture |
| product | text | Product name (9 products, each belongs to one category). | Chair |
| quantity | integer | Units sold on the line (1-5). | 5 |
| discount | decimal | Discount as a fraction of list price (0 to 0.30). 0.10 = 10%. | 0.1 |
| sales | decimal (USD) | Net sales after discount. | 672.79 |
| cost | decimal (USD) | Cost of goods sold for the line. | 627.22 |
| profit | decimal (USD) | sales - cost (negative = loss-making line). | 45.57 |

## Derived fields
| Derived field | Definition |
| --- | --- |
| discount_band (SQL/Excel/Power BI/Python) | 0-9%, 10-19% or 20%+ from discount (>= 0.20 -> 20%+, >= 0.10 -> 10-19%, else 0-9%). |
| loss_flag / loss line | 1 when profit < 0. |
| first_line_of_order (Excel helper) | 1 for the first line of each order, used to count distinct orders. |

## Defects injected into the raw file (so cleaning is a real process)
- Mixed text case and stray spaces in `region`, `category`, `product` (e.g. `EAST`, `  west `).
- `order_date` in two formats (`2025-01-18` and `18-Jan-2025`).
- Money stored as text with symbols (`$1,234.50`) and discounts as text (`10%`).
- Blank `month`, blank `profit`, blank `region` (recoverable from the same order or from sales - cost).
- 35 exact duplicate order lines.

Every defect is recoverable, so the cleaned data equals the originally generated data exactly.
