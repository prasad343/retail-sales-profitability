"""Step 4 - Exploratory data analysis and KPI calculation with pandas / NumPy / Matplotlib / Seaborn.

Input : data/cleaned/retail_orders_clean.csv
Output: outputs/python_results/*.csv  (analysis tables)
        outputs/charts/*.png          (charts used in the README)
Run from anywhere:  python python/04_analysis.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "cleaned" / "retail_orders_clean.csv"
RES = BASE / "outputs" / "python_results"
CHARTS = BASE / "outputs" / "charts"
RES.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

NAVY, TEAL, ORANGE, RED, GREY = "#16394a", "#118a7e", "#e08a2e", "#c0392b", "#8a9ba5"
sns.set_theme(style="whitegrid", font="DejaVu Sans")
plt.rcParams.update({"axes.titleweight": "bold", "axes.titlesize": 13, "figure.dpi": 110})
usd = mtick.FuncFormatter(lambda v, _: f"${v:,.0f}")


def margin(g):
    return round(100 * g["profit"].sum() / g["sales"].sum(), 2)


def load():
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    df["year"] = df["order_date"].dt.year
    df["discount_band"] = pd.cut(df["discount"], [-0.001, 0.0999, 0.1999, 1.0],
                                 labels=["0-9%", "10-19%", "20%+"])
    return df


def summarise(df, by):
    g = df.groupby(by, observed=True).agg(sales=("sales", "sum"), profit=("profit", "sum"),
                                          lines=("line_id", "count"),
                                          loss_lines=("profit", lambda s: int((s < 0).sum()))).reset_index()
    g["margin_pct"] = (100 * g["profit"] / g["sales"]).round(2)
    g["sales"], g["profit"] = g["sales"].round(2), g["profit"].round(2)
    return g


def main():
    df = load()

    # ---------- EDA ----------
    eda = df[["quantity", "discount", "sales", "cost", "profit"]].describe().round(3)
    eda.to_csv(RES / "eda_numeric_summary.csv")
    corr = df[["quantity", "discount", "sales", "profit"]].assign(
        margin=df["profit"] / df["sales"]).corr().round(3)
    corr.to_csv(RES / "eda_correlations.csv")
    print("Correlation of discount with line margin:", corr.loc["discount", "margin"])

    # ---------- KPIs ----------
    kpis = pd.DataFrame([{
        "order_lines": len(df), "orders": df["order_id"].nunique(), "units": int(df["quantity"].sum()),
        "sales": round(df["sales"].sum(), 2), "profit": round(df["profit"].sum(), 2),
        "margin_pct": margin(df), "avg_order_value": round(df["sales"].sum() / df["order_id"].nunique(), 2)}])
    kpis.to_csv(RES / "kpi_summary.csv", index=False)

    category = summarise(df, "category").sort_values("sales", ascending=False)
    region = summarise(df, "region").sort_values("profit", ascending=False)
    monthly = summarise(df.assign(month=df["order_date"].dt.strftime("%Y-%m")), "month")
    yearly = summarise(df, "year")
    product = summarise(df, ["product", "category"]).sort_values("profit", ascending=False)
    discount = summarise(df, "discount_band")
    loss_by_product = product[product["loss_lines"] > 0].copy()
    loss_by_product["loss_value"] = loss_by_product.apply(
        lambda r: round(df[(df["product"] == r["product"]) & (df["profit"] < 0)]["profit"].sum(), 2), axis=1)
    loss_by_product = loss_by_product.sort_values("loss_value")
    matrix = summarise(df, ["region", "category"])

    for name, t in {"category_performance": category, "region_performance": region,
                    "monthly_trend": monthly, "yearly_summary": yearly, "product_performance": product,
                    "discount_impact": discount, "loss_making_products": loss_by_product,
                    "region_category_matrix": matrix}.items():
        t.to_csv(RES / f"{name}.csv", index=False)

    # ---------- charts ----------
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(monthly["month"], monthly["sales"], color=TEAL, marker="o", label="Sales")
    ax.plot(monthly["month"], monthly["profit"], color=ORANGE, marker="o", label="Profit")
    ax.set_title("Monthly sales and profit (USD)")
    ax.yaxis.set_major_formatter(usd)
    ax.set_xticks(range(0, len(monthly), 3))
    ax.set_xticklabels(monthly["month"][::3], rotation=45, ha="right")
    ax.legend()
    fig.tight_layout(); fig.savefig(CHARTS / "monthly_sales_profit.png"); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    sns.barplot(data=category, x="category", y="sales", color=TEAL, ax=axes[0])
    axes[0].set_title("Sales by category"); axes[0].yaxis.set_major_formatter(usd); axes[0].set_xlabel("")
    sns.barplot(data=category, x="category", y="margin_pct", color=NAVY, ax=axes[1])
    axes[1].set_title("Profit margin by category (%)"); axes[1].set_xlabel("")
    fig.tight_layout(); fig.savefig(CHARTS / "category_sales_margin.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    colors = [RED if v < 0 else TEAL for v in discount["margin_pct"]]
    ax.bar(discount["discount_band"].astype(str), discount["margin_pct"], color=colors)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title("Profit margin by discount band (%)")
    for i, v in enumerate(discount["margin_pct"]):
        ax.text(i, v + (0.5 if v >= 0 else -1.5), f"{v:.2f}%", ha="center", fontweight="bold")
    fig.tight_layout(); fig.savefig(CHARTS / "discount_margin.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    p = product.sort_values("profit")
    ax.barh(p["product"], p["profit"], color=[RED if v < 0 else TEAL for v in p["profit"]])
    ax.set_title("Total profit by product"); ax.xaxis.set_major_formatter(usd)
    fig.tight_layout(); fig.savefig(CHARTS / "product_profit.png"); plt.close(fig)

    pivot = matrix.pivot(index="region", columns="category", values="margin_pct")
    fig, ax = plt.subplots(figsize=(6.5, 4))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu", ax=ax, cbar_kws={"label": "Margin %"})
    ax.set_title("Profit margin % by region and category"); ax.set_xlabel(""); ax.set_ylabel("")
    fig.tight_layout(); fig.savefig(CHARTS / "region_category_margin_heatmap.png"); plt.close(fig)

    print(kpis.to_string(index=False))
    print(discount.to_string(index=False))


if __name__ == "__main__":
    main()
