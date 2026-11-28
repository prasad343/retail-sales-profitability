# Test and Validation Report

Everything below was actually executed while building this project. Items that could **not** be verified are listed separately and are **not** marked as passed.

## 1. Summary

| Area | Result | Evidence |
| --- | --- | --- |
| Datasets (raw -> cleaned) | PASS | `outputs/cleaning_log.csv`; cleaning script asserts uniqueness, no nulls, valid ranges |
| SQL (schema, import, 20 queries) | PASS on MariaDB 10.11.14 | `outputs/sql_results/` (9 validation checks, all 0 failures) |
| Python scripts (01 to 05) | PASS | executed end to end; see section 4 |
| Jupyter notebook | PASS | 13 code cells executed, 0 errors |
| SQL vs Python cross-check | PASS (7/7 tables) | `outputs/crosscheck_sql_vs_python.csv` |
| Excel workbook | PASS | 10,656 formulas recalculated with LibreOffice, 0 errors; KPI sheet Status = OK for all rows |
| Web dashboard (`index.html`) | PASS (9/9 checks) | real Chromium via Playwright; `outputs/web_dashboard_tests.csv`; screenshots in `screenshots/` |
| Power BI project (PBIP) - JSON schema validity | PASS | 60 JSON files validated against Microsoft's official schemas |
| Power BI project - static consistency | PASS (7/7) | `outputs/pbip_static_checks.csv` |
| Power BI project - opened/refreshed/rendered in Power BI Desktop | **NOT VERIFIED** | Desktop is Windows-only; see section 8 |
| DAX measures executed | **NOT VERIFIED** | expected values to compare are in `powerbi/VALIDATION_CHECKLIST.md` |
| `.pbix` file | **NOT PRODUCED** | cannot be generated without Power BI Desktop |

## 2. Data cleaning

| step | rows_affected |
| --- | --- |
| raw rows loaded | 2604 |
| text standardised in region | 23 |
| text standardised in category | 20 |
| text standardised in product | 18 |
| dates converted from DD-Mon-YYYY | 82 |
| money text converted to numbers | 72 |
| discount percentages converted | 45 |
| missing month rebuilt | 51 |
| missing profit rebuilt | 40 |
| missing region filled from sibling order line | 30 |
| exact duplicate lines removed | 35 |
| clean rows written | 2569 |

Validation assertions in `python/02_clean_data.py` (the script fails loudly if any is violated) and the cleaned file was compared to the originally generated data: **identical** (so all verified metrics are unchanged).

## 3. SQL validation (MariaDB 10.11.14, run through `python/03_run_sql_mysql.py`)

`failed_rows` must be 0 for every check.

| check_name | failed_rows |
| --- | --- |
| row_count_is_2569 | 0 |
| duplicate_line_id | 0 |
| null_or_blank_region_category_product | 0 |
| month_not_matching_order_date | 0 |
| profit_not_equal_sales_minus_cost | 0 |
| non_positive_quantity_or_sales | 0 |
| discount_outside_0_to_1 | 0 |
| orders_with_multiple_regions | 0 |
| dates_outside_2024_2025 | 0 |

## 4. Python and notebook

Executed in order: `01_generate_data.py`, `02_clean_data.py`, `03_run_sql_mysql.py`, `04_analysis.py`, `05_cross_validate.py`. The notebook was executed with `jupyter nbconvert --execute`; it contains 13 code cells and 0 error outputs.

## 5. SQL vs Python cross-check

Each table below was computed twice, independently (MySQL query vs pandas), and compared (numbers within 0.011, text exactly).

| table | rows | status | detail |
| --- | --- | --- | --- |
| kpi_summary | 1 | PASS | 7 columns compared |
| category_performance | 3 | PASS | 4 columns compared |
| region_performance | 4 | PASS | 4 columns compared |
| monthly_trend | 24 | PASS | 3 columns compared |
| yearly_summary | 2 | PASS | 4 columns compared |
| discount_impact | 3 | PASS | 4 columns compared |
| region_category_matrix | 12 | PASS | 5 columns compared |

## 6. Excel

`excel/retail_sales_analysis.xlsx` (14 sheets) was recalculated with LibreOffice: **10,656 formulas, 0 errors**. Verified by script after recalculation:
- KPI Summary: all 8 reconciled KPIs show Status = OK (Excel value equals the MySQL result).
- Category, Region, Product, Monthly, Discount and Lookup sheets equal the SQL results (sales, profit, orders, loss lines).
- 4 PivotTables (Category, Region x Category, Product, Month) exist on the `Pivot Tables` sheet; their cell values match the SQL totals.
- Data validation (drop-downs and input rules), conditional formatting and 6 native charts are present.
Not verified: opening the file in desktop **Microsoft Excel** (PivotTables were generated through LibreOffice and set to refresh on open), pivot *charts* (not created: normal charts are used instead), and XLOOKUP (deliberately not used because it cannot be tested here; VLOOKUP and INDEX/MATCH are used).

## 7. Web dashboard (HTML)

Tested in headless Chromium (Playwright). KPI values were read from the rendered page and compared with pandas/SQL, unfiltered and under filters.

| check | status | detail |
| --- | --- | --- |
| tab renders: Overview | PASS | nan |
| tab renders: Products | PASS | nan |
| tab renders: Discounts | PASS | nan |
| tab renders: Regions & Trends | PASS | nan |
| tab renders: Findings | PASS | nan |
| unfiltered KPIs equal pandas/SQL | PASS | {'Net sales': '$1,055,174', 'Profit': '$123,732', 'Profit margin': '11.73%', 'Orders': '1,800', 'Avg order value': '$586.21', 'Loss-making lines': '217'} |
| Year=2025 + Category=Technology KPIs equal pandas | PASS | {'Net sales': '$277,291', 'Profit': '$35,457', 'Profit margin': '12.79%', 'Orders': '312', 'Avg order value': '$888.75', 'Loss-making lines': '22'} expected {'sales': np.float64(277290.61), 'profit': np.float64(35457.32), 'margin': np.float64(12.78706119907919), 'orders': 312, 'loss': 22} |
| click-to-filter on chart works | PASS | bar click -> {'region': 'West'} (orders 590.0); legend click -> {'category': 'Technology'} |
| no JavaScript console errors | PASS | nan |

## 8. Power BI

**What was verified**

- Every JSON file of the report (`definition.pbir`, `.pbip`, `.pbism`, `report.json`, pages, visuals, `.platform`) validates against Microsoft's published schemas (60 files, 0 problems).
- Static consistency script (`outputs/pbip_static_checks.csv`):

| check | status | detail |
| --- | --- | --- |
| relationship columns exist | PASS | 3 relationships |
| sortByColumn targets exist | PASS | 2 sort columns |
| DAX references resolve to measures/columns | PASS | 21 measures checked |
| visual field bindings exist in model | PASS | 47 visuals |
| visual names unique per page | PASS | [] |
| pages.json lists every page folder | PASS | 5 pages |
| embedded data Src_Sales equals CSV | PASS | 2569 rows x 12 columns |

**What could NOT be verified (honest disclosure)**

- The project was **not opened in Power BI Desktop**. Desktop runs only on Windows, so a refresh, a render check of every visual, slicer/interaction testing and screenshots were **not possible**.
- The TMDL semantic model was written by hand following Microsoft's documented syntax. It was **not loaded by the Tabular Object Model**. (Microsoft's Linux modeling tool exists but requires accepting a license (EULA) that only you should accept, so it was not used.)
- DAX measures were **not executed**. Their expected values (calculated independently in pandas) are in `powerbi/VALIDATION_CHECKLIST.md`.
- No `.pbix` was created. Open the `.pbip` in Power BI Desktop and use File > Save as to create one.
- Expect to possibly fix small things when you first open it. If Desktop reports an error, the message normally names the file and line; the model and report are plain text, so fixes are quick.

## 9. Other things not verified

- SQL was tested on **MariaDB 10.11**, not Oracle MySQL 8. The scripts use only syntax shared by both (CTEs, window functions, recursive CTE, `LOAD DATA LOCAL INFILE`), but run them once on MySQL 8 to be sure.
- The Excel PivotTables were generated through LibreOffice and have not been opened in desktop Microsoft Excel.
- Pivot **charts** were not created (regular Excel charts are used).
- GitHub Pages hosting was not tested (the file is a single self-contained `index.html`, and works when opened directly from disk).
- No repository URL or live-dashboard link exists yet, so none appears in the README.
