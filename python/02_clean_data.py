"""Step 2 - Clean the raw retail extract.

Input : data/raw/retail_orders_raw.csv
Output: data/cleaned/retail_orders_clean.csv
        outputs/cleaning_log.csv   (what was fixed and how many rows were affected)

Cleaning rules (all documented in documentation/DATA_CLEANING.md):
  1. Trim whitespace and standardise text case for region / category / product.
  2. Parse order_date from mixed formats (YYYY-MM-DD and DD-Mon-YYYY) to ISO dates.
  3. Convert money text ("$1,234.50") to numbers; convert discount text ("10%") to fractions.
  4. Rebuild missing month from order_date; rebuild missing profit as sales - cost.
  5. Fill a missing region from another line of the same order (one region per order).
  6. Remove exact duplicate order lines (same line_id and same values).
  7. Validate: unique line_id, no nulls, quantity > 0, 0 <= discount <= 1, sales - cost = profit.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "retail_orders_raw.csv"
CLEAN = BASE / "data" / "cleaned" / "retail_orders_clean.csv"
LOG = BASE / "outputs" / "cleaning_log.csv"


def money(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(r"[$,\s]", "", regex=True), errors="coerce")


def main():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    log = [("raw rows loaded", len(df))]

    for col in ["region", "category", "product"]:
        before = df[col].copy()
        df[col] = df[col].str.strip().str.title()
        log.append((f"text standardised in {col}", int((before != df[col]).sum())))

    iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    alt = pd.to_datetime(df["order_date"], format="%d-%b-%Y", errors="coerce")
    parsed = iso.fillna(alt)
    log.append(("dates converted from DD-Mon-YYYY", int(iso.isna().sum())))
    assert parsed.notna().all(), "Unparseable dates found"
    df["order_date"] = parsed.dt.strftime("%Y-%m-%d")

    text_money = df["sales"].str.contains(r"[$,]") | df["cost"].str.contains(r"[$,]")
    log.append(("money text converted to numbers", int(text_money.sum())))
    df["sales"] = money(df["sales"])
    df["cost"] = money(df["cost"])

    pct = df["discount"].str.endswith("%")
    log.append(("discount percentages converted", int(pct.sum())))
    df["discount"] = pd.to_numeric(df["discount"].str.rstrip("%"), errors="coerce")
    df.loc[pct, "discount"] = df.loc[pct, "discount"] / 100

    miss_month = df["month"].str.strip() == ""
    log.append(("missing month rebuilt", int(miss_month.sum())))
    df["month"] = parsed.dt.strftime("%Y-%m")

    miss_profit = df["profit"].str.strip() == ""
    log.append(("missing profit rebuilt", int(miss_profit.sum())))
    df["profit"] = pd.to_numeric(df["profit"].replace("", pd.NA))
    df.loc[miss_profit, "profit"] = (df.loc[miss_profit, "sales"] - df.loc[miss_profit, "cost"]).round(2)

    miss_region = df["region"] == ""
    log.append(("missing region filled from sibling order line", int(miss_region.sum())))
    known = df[~miss_region].drop_duplicates("order_id").set_index("order_id")["region"]
    df.loc[miss_region, "region"] = df.loc[miss_region, "order_id"].map(known)

    df["quantity"] = df["quantity"].astype(int)
    before = len(df)
    df = df.drop_duplicates()
    log.append(("exact duplicate lines removed", before - len(df)))

    # ---- validation (fails loudly if any rule is broken) ----
    assert df["line_id"].is_unique, "duplicate line_id after cleaning"
    assert df.notna().all().all(), "nulls remain"
    assert (df["quantity"] > 0).all()
    assert df["discount"].between(0, 1).all()
    assert ((df["sales"] - df["cost"] - df["profit"]).abs() < 0.011).all()
    assert set(df["region"]) == {"East", "West", "Central", "South"}
    assert set(df["category"]) == {"Technology", "Furniture", "Office Supplies"}

    df = df.sort_values(["order_date", "line_id"]).reset_index(drop=True)
    df["discount"] = df["discount"].map(lambda v: format(v, "g"))
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    log.append(("clean rows written", len(df)))
    pd.DataFrame(log, columns=["step", "rows_affected"]).to_csv(LOG, index=False)
    print(pd.DataFrame(log, columns=["step", "rows_affected"]).to_string(index=False))


if __name__ == "__main__":
    main()
