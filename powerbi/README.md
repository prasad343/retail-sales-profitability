# Native Power BI project (PBIP)

Folder `RetailSalesProfitability.Report` + `RetailSalesProfitability.SemanticModel` + `RetailSalesProfitability.pbip` is a **Power BI Project** (PBIR report format + TMDL semantic model), the officially supported text-based project format.

## How to open
1. Install **Power BI Desktop** (Windows, free) and enable *File > Options > Preview features > Power BI Project (.pbip) save option* and *Store semantic model using TMDL format* if Desktop asks.
2. Double-click `RetailSalesProfitability.pbip` (or File > Open).
3. Click **Refresh**. The data is embedded in the model (Power Query "Enter Data" style) so **no file path or setup is needed**.
4. Optional: File > **Save as** a `.pbix` for a single file. Take screenshots of each page and save them in `../screenshots/` as `powerbi_01_overview.png`, etc.

> **Status honesty:** this project was generated and checked **without** Power BI Desktop (Windows-only). It passes Microsoft's JSON schemas and a static consistency check, but it has not been opened, refreshed or rendered in Desktop, and the DAX has not been executed. Use `VALIDATION_CHECKLIST.md` to verify the numbers.

## Data model (star schema)
| Table | Role | Source |
| --- | --- | --- |
| `Sales` | Fact: one row per order line | Power Query: shared query `Src_Sales` (embedded copy of `data/cleaned/retail_orders_clean.csv`) + added columns `discount_band`, `discount_band_order` |
| `Calendar` | Date dimension (2024-01-01 to 2025-12-31) | Power Query: `List.Dates` + Year, Quarter, Month, Year Month |
| `Product` | Dimension: product, category | Power Query: distinct from `Src_Sales` |
| `Region` | Dimension: region | Power Query: distinct from `Src_Sales` |

Relationships (many-to-one, single direction): `Sales[order_date]` -> `Calendar[Date]`, `Sales[product]` -> `Product[product]`, `Sales[region]` -> `Region[region]`.

## Power Query transformations
Embedded data decoded and typed (`Table.TransformColumnTypes`), discount band and sort order added (`Table.AddColumn`), dimensions built with `Table.SelectColumns` + `Table.Distinct` + `Table.Sort`, calendar generated with `List.Dates`. To use the CSV instead of the embedded copy, replace the `Source` step of `Src_Sales` with `Csv.Document(File.Contents(DataFolder & "retail_orders_clean.csv"), [Delimiter=",", Encoding=65001])` + `Table.PromoteHeaders`, where `DataFolder` is a Power Query parameter you create (not tested).

## DAX measures (table `Sales`)
Core: Net Sales, Total Profit, Total Cost, Profit Margin %, Orders, Order Lines, Units Sold, Avg Order Value. Discount and loss: Avg Discount %, Loss-making Lines, Loss Line Rate, Loss Value. Time intelligence: Net Sales PY, Net Sales YoY %, Net Sales MoM %, Net Sales 3M Avg, Cumulative Profit. Ranking and share: Net Sales Share %, Profit Share %, Product Profit Rank, Margin vs Company (pts).

Example:
```
Profit Margin % = DIVIDE([Total Profit], [Net Sales])
Net Sales YoY % = DIVIDE([Net Sales] - [Net Sales PY], [Net Sales PY])
Loss-making Lines = CALCULATE(COUNTROWS(Sales), Sales[profit] < 0)
```

## Report pages
1. **Executive Overview**: 3 slicers, 6 KPI cards, monthly line chart, donut, region bar, product bar, discount-band column chart.
2. **Product & Category**: matrix scorecard, margin bar, loss-value bar, table of loss-making lines (visual filter profit < 0).
3. **Discount Impact**: margin and loss-rate by band, scatter of discount vs margin by product, band matrix.
4. **Regional & Trends**: region scorecard, region x category matrix, 3-month average, cumulative profit, YoY %.
5. **Findings & Recommendations**: text summary.

Report filter: `Calendar[Year]` in (2024, 2025). Visual interactions: the donut and region bar do not filter the monthly line chart (set to *No impact*). Theme: `CorporateAnalytics` (navy / teal / orange palette, Segoe UI).
