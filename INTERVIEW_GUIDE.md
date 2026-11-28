# Interview Guide: Retail Sales & Profitability Intelligence

Written in simple language so you can explain, reproduce and defend every part of the project. Read the project once, then practise the answers out loud.

## 1. 30-second introduction
"I built an end-to-end analytics project for a fictional retailer. I cleaned a messy sales file with Python, loaded it into MySQL, wrote KPI and window-function queries, built an Excel workbook with live formulas, a Power BI project and a web dashboard. The analysis shows that discounts of 20% and above lose money, and that a few products such as Laptop and Bookcase are responsible for most loss-making lines, so I recommend a discount cap and price floors."

## 2. Detailed explanation (2 minutes)
1. **Problem:** a retailer sells well but does not know where it earns or loses profit.
2. **Data:** 2,569 synthetic order lines (1,800 orders, 650 customers, 2024-2025). A raw version with injected defects (duplicates, mixed date formats, `$` text, blanks) and a cleaned version.
3. **Cleaning:** Python script with logged steps and assertions; cleaned data equals the generated truth.
4. **SQL:** schema, import, validation, KPI queries, advanced queries (CTEs, window functions, subqueries), tested on a real database.
5. **Excel:** live formulas (SUMIFS, COUNTIFS, VLOOKUP, INDEX/MATCH), pivots, drop-downs, conditional formatting, dashboard.
6. **Power BI:** star schema, DAX measures, 5 pages, theme.
7. **Web dashboard:** same KPIs in a browser, with filters.
8. **Result:** net sales $1,055,174, profit $123,732, margin 11.73%; discount, product and seasonality insights; recommendations.

## 3. Technologies used
MySQL (SQL: joins, CTEs, window functions), Python (pandas, NumPy, Matplotlib, Seaborn), Jupyter, Excel (formulas, PivotTables, validation), Power BI (Power Query, DAX, PBIP/TMDL), HTML/JavaScript web dashboard, Git/GitHub.

## 4. Dataset explanation
Each row is one **order line** (one product in one order). Key columns: `order_id`, `order_date`, `region`, `category`, `product`, `quantity`, `discount`, `sales` (after discount), `cost`, `profit = sales - cost`. See `documentation/DATA_DICTIONARY.md`. The data are synthetic and say so everywhere.

## 5. SQL questions
**Q1. What does your database look like?**

One table, `retail_orders`, with one row per order line (2,569 rows). `line_id` is the primary key. I added indexes on order date, region and category/product to speed up grouping. Constraints make sure quantity is positive and discount is between 0 and 1.

**Q2. How do you count orders when an order has several lines?**

`COUNT(DISTINCT order_id)`. `COUNT(*)` would count lines, not orders. This is why the project has 2,569 lines but 1,800 orders.

**Q3. Why is profit margin `SUM(profit)/SUM(sales)` and not `AVG(profit/sales)`?**

The average of row margins treats a $5 line and a $5,000 line equally and gives a wrong overall margin. Aggregate first, then divide. I also use `NULLIF` / `DIVIDE` to avoid division by zero.

**Q4. Show a CTE you wrote.**

`yoy_monthly_growth` first builds a monthly sales table in a CTE, then uses `LAG(sales, 12) OVER (ORDER BY month)` to compare each month with the same month a year earlier.

**Q5. Where did you use window functions?**

`RANK()` and `DENSE_RANK()` for product profit ranking (overall and per category), `SUM() OVER` for cumulative profit and category share of total, `AVG() OVER (ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` for the 3-month moving average, `LAG` for year-over-year.

**Q6. What is the difference between WHERE and HAVING?**

WHERE filters rows before grouping; HAVING filters groups after aggregation. Example: `HAVING SUM(profit) < 0` keeps only product/discount combinations that lose money in total.

**Q7. How did you find loss-making products?**

`SUM(profit < 0)` counts loss lines per product and `SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END)` gives the loss value. Laptop (32 lines) and Bookcase (91 lines) lose the most money on individual lines.

**Q8. How did you validate the data in SQL?**

`03_data_validation.sql` returns one row per check with the number of failing rows: duplicate keys, month not matching the date, profit not equal to sales minus cost, discount out of range, dates out of range. All must be 0.

**Q9. A bug you hit while testing the SQL?**

I named an output column `lines`, which is a reserved word in MySQL (`LINES TERMINATED BY`). The query failed on the real database; I renamed it `line_count`. This is why I test queries on a real engine instead of only writing them.

**Q10. INNER JOIN vs LEFT JOIN?**

INNER returns only matching rows; LEFT keeps all rows from the left table and fills NULL where nothing matches. This single-table project mainly needs grouping, but the Power BI model uses the same idea through relationships to dimension tables.

**Q11. How would you speed up a slow query?**

Check the execution plan (`EXPLAIN`), add an index on the filter/join column, select only needed columns, avoid functions on indexed columns in WHERE (e.g. use a date range instead of `YEAR(order_date) = 2025`), and pre-aggregate if needed.

## 6. Excel questions
**Q1. Which Excel functions did you use?**

SUMIFS and COUNTIFS for conditional totals, SUMPRODUCT for a weighted calculation, VLOOKUP and INDEX/MATCH for lookups, IF and IFERROR for logic and error handling, RANK, YEAR, ROUND, CORREL. I did not use XLOOKUP because it only exists in Excel 365/2021 and I could not test it.

**Q2. VLOOKUP vs INDEX/MATCH?**

VLOOKUP searches the first column of a range and returns a column to the right by number; it breaks if columns move. INDEX/MATCH can look left or right and survives column inserts. Both are used on the `Lookup Tool` sheet.

**Q3. How do you count distinct orders in Excel?**

A helper column marks the first line of each order: `=IF(COUNTIF($B$2:B2,B2)=1,1,0)`. Summing the helper gives distinct orders (1,800).

**Q4. What is data validation?**

A rule on a cell. I used drop-down lists (product, region) for the lookup tool and input rules on the data (discount 0-1, positive quantity).

**Q5. What is conditional formatting used for here?**

Colour scales on margin, data bars on sales and profit, red text for negative growth and loss rates >= 25%.

**Q6. How did you make sure the Excel numbers are right?**

The KPI Summary sheet places the Excel result next to the MySQL result and shows OK/CHECK. All rows show OK.

**Q7. What is a PivotTable and what did you build?**

A PivotTable summarises a table by dragging fields into rows, columns and values. The workbook has four (category, region x category, product, month). I generated them through LibreOffice, so I tell people they have not been tested in desktop Excel.

**Q8. Why `IFERROR`?**

To return a clean fallback (0 or n/a) when a lookup finds nothing or a division has a zero denominator, instead of showing #N/A or #DIV/0! in a report.

## 7. Python questions
**Q1. What does the cleaning script do?**

It reads the raw CSV as text, standardises text case, parses two date formats, converts `$1,234.50` and `10%` to numbers, rebuilds missing month/profit, fills missing region from the same order, removes exact duplicates, then asserts quality rules. A log of how many rows each step touched is saved.

**Q2. Why read the CSV with `dtype=str`?**

So pandas does not guess types. I convert each column deliberately; otherwise `$1,234.50` or a blank could silently turn a column into text or NaN.

**Q3. `loc` vs `iloc`?**

`loc` selects by label/condition (`df.loc[df.profit < 0]`), `iloc` by integer position.

**Q4. How do you find duplicates?**

`df.duplicated()` flags repeated rows and `df.drop_duplicates()` removes them. I only drop rows where every column matches.

**Q5. What does `groupby` do?**

Splits data into groups, applies an aggregation and combines the result, e.g. `df.groupby('category').agg(sales=('sales','sum'))`.

**Q6. How did you prove SQL and Python agree?**

`05_cross_validate.py` loads each SQL result and the matching pandas result, aligns them by key and compares every shared column (numbers within a cent). 7 of 7 tables pass.

**Q7. What charts did you make and why?**

Line for trends, bars for comparisons, a diverging bar (red for negative) for margin by discount band, heatmap for region x category. Matplotlib/Seaborn, same palette as the dashboards.

**Q8. What does a correlation of -0.59 between discount and margin mean?**

Higher discounts go with lower line margins, fairly strongly. It does not prove discounts cause the drop, because discounts are not randomly assigned.

## 8. Power BI and DAX questions
**Q1. What is a star schema and why use it?**

One fact table (Sales) surrounded by dimension tables (Calendar, Product, Region). It is simple, fast, and lets slicers on dimensions filter the fact table through one-to-many relationships.

**Q2. Explain `Profit Margin % = DIVIDE([Total Profit], [Net Sales])`.**

A measure is calculated at query time in the current filter context. It re-evaluates for every visual (per month, per product, total). `DIVIDE` returns blank instead of an error when the denominator is 0.

**Q3. Measure vs calculated column?**

A calculated column is computed per row at refresh and stored; a measure is computed on the fly from the visual's filters. I used measures for KPIs and Power Query columns for the discount band.

**Q4. What is filter context? Give an example.**

The set of filters active for a calculation: slicers, row/column fields, visual filters. In the product bar chart, the `Total Profit` measure for 'Laptop' is evaluated with Product = Laptop applied.

**Q5. How does `CALCULATE` work?**

It changes filter context. `Loss-making Lines = CALCULATE(COUNTROWS(Sales), Sales[profit] < 0)` counts rows with the extra condition profit < 0.

**Q6. How did you do year-over-year?**

`Net Sales PY = CALCULATE([Net Sales], SAMEPERIODLASTYEAR(Calendar[Date]))`, then `DIVIDE([Net Sales] - [Net Sales PY], [Net Sales PY])`. It needs a proper date table marked as date, which I built with Power Query.

**Q7. What does `ALLSELECTED` do in the share measure?**

It removes the filter coming from the visual's own rows but keeps outer slicers, so a category's share of 'what the user selected' is correct.

**Q8. What is Power Query?**

The data-preparation layer (M language): connect, clean, reshape. In this project it types the columns, adds the discount band, builds the dimensions with `Table.Distinct` and generates the calendar.

**Q9. What is a PBIP project and why use it?**

A folder of text files (TMDL for the model, PBIR/JSON for the report) instead of one binary .pbix. It works with Git, can be diffed and reviewed, and can be generated by code. Honest note: I generated it without Desktop and listed the checks I could not run.

**Q10. How do you control visual interactions?**

In Desktop: Format > Edit interactions. In the project they are saved in each page's `visualInteractions`. The donut and region bars are set to not filter the line chart.

**Q11. How would you improve performance?**

Star schema, only needed columns, measures instead of calculated columns, avoid bi-directional relationships, aggregate large tables, use a date table.

## 9. Business Analyst questions
**Q1. What was the business problem?**

Management could not see where profit was made or lost. They suspected discounts and a few products. I built one view of sales, profit, discounts, products and regions.

**Q2. Who are the stakeholders?**

Head of sales, finance manager, pricing manager and executives. Each has different questions; the dashboard has pages for each.

**Q3. How did you turn questions into KPIs?**

I listed the business questions first, then defined each KPI precisely (see `BUSINESS_ANALYSIS.md`) so SQL, Excel, Python and Power BI use the same formula.

**Q4. What did you recommend, and what evidence supports it?**

Cap discounts at 15-20% because the 20%+ band has a -3.40% margin and 42% of its lines lose money. Add price floors for Laptop/Bookcase (largest loss values).

**Q5. What are the limitations?**

Synthetic data, one fictional retailer, no returns/shipping/overheads, descriptive not causal.

**Q6. How would you measure whether your recommendation worked?**

Run a controlled test: cap discounts in some stores/regions, compare margin and sales volume against a control group for 8-12 weeks.

**Q7. How do you handle stakeholders who disagree with the numbers?**

Show the definition, the query and the reconciliation across tools. Agreeing the KPI definition up front prevents most disputes.

**Q8. What would you do next?**

Add returns and shipping cost, build a forecast, test price elasticity, and automate refresh from a real database.

## 10. Project challenges (use these for "tell me about a challenge")
1. **Keeping every tool consistent.** I calculated each KPI in SQL, pandas and Excel and wrote scripts that compare them, so a mismatch is caught automatically.
2. **Testing SQL on a real engine.** The first run found a reserved-word bug (`lines`) and a precision difference; both were fixed.
3. **Making messy raw data on purpose.** I injected recoverable defects (duplicates, mixed formats) so cleaning is a real, repeatable process, and checked the cleaned file equals the original.
4. **Power BI without Desktop.** I generated a PBIP project, validated it against Microsoft's schemas and wrote an expected-values checklist; I say clearly that I could not open it in Desktop.
5. **Distinct counts.** Orders have several lines, so a naive count overstates orders (2,569 lines vs 1,800 orders).

## 11. Business insights to quote
- 20%+ discounts: margin -3.40%, 42% of lines lose money; below 10% there are no loss lines.
- Laptop and Bookcase lose the most on individual lines ($3,159 and $2,428).
- Technology earns the most profit ($72,544); Office Supplies has the best margin (26.64%).
- West is the strongest region ($42,587 profit).
- Sales fell 3.3% in 2025 and margin slipped from 11.89% to 11.56%.
- Nov-Dec are the peak months.

## 12. Common technical follow-ups
**Q1. Why not use a bigger public dataset?**

I wanted full control: reproducible, license-clean, with known defects to demonstrate cleaning. I label it synthetic everywhere. With a real dataset the same pipeline applies.

**Q2. Is the data real?**

No. It is synthetic and says so in every README and dashboard. I never present it as a real company.

**Q3. What would you change with real data?**

Add data-quality rules for the real defects, check seasonality and outliers, and confirm KPI definitions with finance.

**Q4. How do you know the dashboard numbers are correct?**

Every KPI is reconciled across SQL, pandas, Excel and the web dashboard (automated tests). For Power BI I provide expected values to compare because I could not run Desktop.

**Q5. Explain the discount analysis to a non-technical manager.**

When we give 20% or more off, we lose money on average. Below 10% we earn about 18 cents profit per dollar of sales. Let's cap deep discounts.

**Q6. What if two products have the same profit - how does RANK behave?**

RANK gives them the same rank and skips the next number; DENSE_RANK does not skip.

**Q7. What is the difference between a dashboard and a report?**

A dashboard gives a quick overview of KPIs; a report lets you explore in detail. This project has an overview page and detail pages.

**Q8. What is one thing you are not satisfied with?**

I could not test the Power BI report inside Desktop. My first task after receiving the files is to open it, tick the checklist and add real screenshots.

## 13. How to reproduce the project (so you can answer "did you really build this?")
```
pip install -r requirements.txt
python python/01_generate_data.py     # raw data
python python/02_clean_data.py        # cleaned data + cleaning log
python python/03_run_sql_mysql.py     # needs MySQL running (see README)
python python/04_analysis.py          # results + charts
python python/05_cross_validate.py    # SQL vs pandas check
```
