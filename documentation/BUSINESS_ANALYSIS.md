# Business Analysis: Retail Sales & Profitability

## 1. Business problem
A (fictional) retail company grew sales but management cannot see **where profit is made or lost**. Leaders suspect that heavy discounting and a few products are eroding margin, but there is no single view of revenue, profit, products, regions and discounts.

## 2. Business objectives
1. Measure revenue, profit and margin and track them over time.
2. Find which categories, products and regions create or destroy profit.
3. Quantify the effect of discounting on margin.
4. Identify loss-making products and order lines.
5. Give management a self-service dashboard and clear, evidence-based recommendations.

## 3. Stakeholders and what they need
| Stakeholder | Need |
| --- | --- |
| Head of Sales | Sales trend, region and product performance, targets |
| Finance manager | Profit and margin by category/product, loss lines |
| Pricing / merchandising manager | Discount policy impact, price floors |
| Executive team | One-page KPI overview and recommendations |

## 4. Functional requirements
- FR1 Show net sales, profit, margin, orders, average order value, loss-making lines.
- FR2 Filter by year, category, region, product and discount band.
- FR3 Monthly and yearly trends with year-over-year and moving average.
- FR4 Product scorecard with rank, margin and loss-line count.
- FR5 Discount band analysis and list of loss-making lines.
- FR6 All KPI values must be identical in SQL, Excel, Python, Power BI and the web dashboard.
- FR7 Data cleaning must be reproducible and documented.

## 5. KPI definitions
| KPI | Definition | Formula |
| --- | --- | --- |
| Net sales | Sum of `sales` (after discount) | SUM(sales) |
| Profit | Sum of `profit` | SUM(profit) |
| Profit margin | Total profit / total net sales (never an average of row margins) | SUM(profit) / SUM(sales) |
| Orders | Distinct `order_id` | COUNT(DISTINCT order_id) |
| Average order value | Net sales / orders | SUM(sales) / COUNT(DISTINCT order_id) |
| Loss-making lines | Order lines with profit < 0 | COUNT(*) WHERE profit < 0 |
| Loss line rate | Loss-making lines / all lines |  |
| Discount band | 0-9%, 10-19%, 20%+ | CASE on discount |
| YoY growth | Sales vs same period last year | Power BI: SAMEPERIODLASTYEAR |

## 6. Business questions answered
1. How much did we sell and earn, and how did it trend? (`monthly_trend`, `yearly_summary`)
2. Which categories, regions and products make the most profit? (`category_performance`, `region_performance`, `product_performance`)
3. Which products lose money? (`loss_making_products`)
4. Do discounts hurt margin, and from which level? (`discount_impact`)
5. Is there seasonality? (`peak_season_vs_rest`)

## 7. Methodology
Raw data -> cleaned with Python -> loaded to MySQL -> KPI queries (SQL) -> independent pandas calculation -> Excel formulas -> Power BI model and web dashboard. Each stage is reconciled to the others (see `TEST_REPORT.md`). Ratios are always aggregate-then-divide.

## 8. Key findings (synthetic data)
- Net sales **$1,055,174**, profit **$123,732**, margin **11.73%** over 1,800 orders; average order value $586.21.
- Sales by year: 2024 $536,509 (11.89% margin); 2025 $518,665 (11.56% margin). Sales fell 3.3% and margin slipped.
- **Discounts**: 0-9% band margin 18.13% (no loss lines); 10-19% margin 8.90% (47 loss lines); **20%+ margin -3.40%** with 170 of 402 lines (42%) losing money. Total profit in the 20%+ band is $-5,086.
- **Products**: Laptop (32 loss lines, $3,159 lost) and Bookcase (91, $2,428) lose the most. Lowest margin: Bookcase 5.01%.
- **Categories**: Technology $72,544 profit (12.69%); Furniture $40,971 (9.21%); Office Supplies $10,218 (26.64%, best margin).
- **Regions**: West $42,587, East $31,705, Central $25,167, South $24,273.
- **Seasonality**: Nov-Dec average monthly sales $66,464 vs $39,466 for Jan-Oct.

## 9. Recommendations (each tied to the evidence above)
1. **Cap discounts** at 15-20% unless approved. Lines with 20%+ discount lose money in aggregate.
2. **Set price floors and review supplier cost** for Laptop and Bookcase (largest loss values; Bookcase lowest margin).
3. **Protect Technology and Office Supplies** (profit and margin leaders); investigate why Furniture margin is only 9.2%.
4. **Plan for Nov-Dec** peak demand and avoid blanket deep discounts when demand is already high.
5. **Monitor the 2025 margin decline** (11.89% to 11.56%) with the monthly margin view.

## 10. Data limitations
Synthetic data for one fictional retailer; no returns, shipping, overhead or customer demographics; the discount-margin link is **descriptive, not causal** (discounts are not randomly assigned); two years only; product prices are fixed per product.

## 11. Future improvements
Add returns and shipping cost; test discount caps with an A/B experiment; price elasticity modelling; forecasting; automate refresh from a real database; row-level security in Power BI.
