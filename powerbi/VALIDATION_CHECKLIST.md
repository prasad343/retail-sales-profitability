# Power BI validation checklist (expected values)

The DAX measures in this report **could not be executed in the environment that built it** (Power BI Desktop and the Analysis Services engine are Windows-only). The values below were computed independently with pandas from `data/cleaned/`, using the same business definitions as the measures. After you open the project in Power BI Desktop, set the slicers shown in each column and compare the visual values with this table.

If a number differs, check (1) the slicer selection, (2) that the data refreshed, and (3) the measure definition in the Model view. Please treat a mismatch as a bug to fix, not as something to ignore.

## How to test
1. Open `powerbi/*.pbip` in Power BI Desktop (see `powerbi/README.md`).
2. Go to the Overview page, clear all slicers, and compare the **No filter** column.
3. Apply the slicer combination named in each other column and compare again.
4. Tick the checklist at the bottom as you go.

## Expected values

| Measure | No filter | Year = 2025 | Category = Technology, Region = West |
| --- | --- | --- | --- |
| Net Sales | $1,055,174 | $518,665 | $209,422 |
| Total Profit | $123,732 | $59,955 | $26,479 |
| Profit Margin % | 11.73% | 11.56% | 12.64% |
| Orders | 1,800 | 912 | 223 |
| Order Lines | 2,569 | 1,316 | 243 |
| Units Sold | 7,765 | 3,977 | 734 |
| Avg Order Value | $586.21 | $568.71 | $939.11 |
| Avg Discount % | 8.67% | 8.77% | 9.04% |
| Loss-making Lines | 217 | 113 | 15 |
| Loss Line Rate | 8.45% | 8.59% | 6.17% |
| Loss Value | $-8,165 | $-4,658 | $-1,182 |

With Year = 2025 selected, **Net Sales YoY %** = -3.33% (2025 $518,665 vs 2024 $536,509).

## Tick list
- [ ] Project opens without errors (Power Query loads the embedded data on the first refresh)
- [ ] All 5 pages render with no red "can't display this visual" icons
- [ ] No-filter KPI values match the first column
- [ ] Each slicer combination above matches
- [ ] Cross-filtering works (click a bar and the other visuals update; the donut/bar visuals marked "NoFilter" in the interaction settings do not filter the line chart)
- [ ] Relationships view shows the star schema documented in `powerbi/README.md`
- [ ] Save a copy as `.pbix` (File > Save as) if you want a single-file version
