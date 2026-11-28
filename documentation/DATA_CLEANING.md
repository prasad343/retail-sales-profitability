# Data Cleaning Methodology

Script: `python/02_clean_data.py` (pandas). Input `data/raw/retail_orders_raw.csv` -> output `data/cleaned/retail_orders_clean.csv`. Every step is logged in `outputs/cleaning_log.csv`.

## Steps and results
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

## Rules
1. **Trim and standardise text** (`str.strip().str.title()`) for region, category and product.
2. **Parse dates** from two formats into ISO `YYYY-MM-DD`; the script stops if any date cannot be parsed.
3. **Convert text numbers**: remove `$` and `,` from money; convert `10%` to `0.10`.
4. **Rebuild derivable fields**: `month` from the date; `profit = sales - cost` (rounded to 2 decimals).
5. **Fill missing region** from another line of the same order (an order has one region). The injected blanks only occur on orders that have another line.
6. **Remove exact duplicates** after standardisation.
7. **Validate** with assertions: unique `line_id`, no nulls, `quantity > 0`, `0 <= discount <= 1`, `|sales - cost - profit| < 0.011`, expected region/category values.

## Why these choices
- Rules 4 and 5 use information already in the data, so no value is guessed. If a value could not be recovered, the right action would be to flag or drop the row and document it; that situation does not occur here.
- Duplicates are removed only when **all** columns match, so two genuine identical-looking orders with different `line_id` are never merged.
