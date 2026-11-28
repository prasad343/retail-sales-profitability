"""Step 1 - Generate the synthetic retail dataset and a deliberately "dirty" raw extract.

Output (relative to the repository root):
  data/raw/retail_orders_raw.csv   <- messy file, like a real system export

The business data is synthetic (fixed random seed) and describes a fictional retailer.
The raw file receives injected defects (duplicates, mixed text case, text-formatted
numbers, mixed date formats, blanks) so that the cleaning step is a real, testable process.
Every injected defect is recoverable, so the cleaned data equals the originally generated data.
"""
from pathlib import Path
import csv
import random
from datetime import date, timedelta

BASE = Path(__file__).resolve().parents[1]
COLUMNS = ["line_id", "order_id", "order_date", "month", "customer_id", "region",
           "category", "product", "quantity", "discount", "sales", "cost", "profit"]


def generate_clean_rows():
    r = random.Random(20261126)
    rows = []
    start = date(2024, 1, 1)
    products = {
        "Technology": [("Laptop", 620, .19), ("Monitor", 220, .22), ("Headphones", 85, .34)],
        "Furniture": [("Desk", 280, .20), ("Chair", 155, .18), ("Bookcase", 190, .13)],
        "Office Supplies": [("Notebook", 12, .37), ("Printer Paper", 18, .28), ("Pens", 8, .40)],
    }
    for order in range(1, 1801):
        d = start + timedelta(days=r.choices(
            range(731),
            weights=[1.7 if (start + timedelta(days=i)).month in (11, 12) else 1 for i in range(731)])[0])
        region = r.choices(["East", "West", "Central", "South"], [.26, .34, .22, .18])[0]
        customer = f"C{r.randint(1, 650):04d}"
        for line in range(1, r.choices([1, 2, 3], [.65, .28, .07])[0] + 1):
            cat = r.choices(list(products), [.30, .28, .42])[0]
            product, price, margin = r.choice(products[cat])
            quantity = r.randint(1, 5)
            discount = r.choices([0, .05, .10, .15, .20, .30], [.25, .22, .22, .15, .11, .05])[0]
            gross = round(price * quantity * r.uniform(.92, 1.08), 2)
            sales = round(gross * (1 - discount), 2)
            cost = round(gross * (1 - margin) * r.uniform(.97, 1.03), 2)
            rows.append(dict(line_id=f"L{order:04d}-{line}", order_id=f"O{order:04d}",
                             order_date=d.isoformat(), month=d.strftime("%Y-%m"),
                             customer_id=customer, region=region, category=cat, product=product,
                             quantity=quantity, discount=discount, sales=sales, cost=cost,
                             profit=round(sales - cost, 2)))
    return sorted(rows, key=lambda x: (x["order_date"], x["line_id"]))


def make_dirty(rows, seed=7):
    """Return dict rows with injected, recoverable data-quality defects."""
    rnd = random.Random(seed)
    raw = [dict(r) for r in rows]
    order = list(range(len(raw)))
    rnd.shuffle(order)

    def take(n):
        return [order.pop() for _ in range(n)]

    for i in take(60):                      # inconsistent text case / stray spaces
        col = rnd.choice(["region", "category", "product"])
        raw[i][col] = rnd.choice([str.upper, str.lower, lambda s: f"  {s} "])(raw[i][col])
    for i in take(80):                      # mixed date format (DD-Mon-YYYY)
        y, m, d = raw[i]["order_date"].split("-")
        raw[i]["order_date"] = date(int(y), int(m), int(d)).strftime("%d-%b-%Y")
    for i in take(70):                      # money stored as text with symbol/thousand separators
        raw[i]["sales"] = f"${raw[i]['sales']:,.2f}"
        raw[i]["cost"] = f"${raw[i]['cost']:,.2f}"
    for i in take(45):                      # discount stored as percentage text
        raw[i]["discount"] = f"{raw[i]['discount'] * 100:g}%"
    for i in take(50):                      # missing month (derivable from order_date)
        raw[i]["month"] = ""
    for i in take(40):                      # missing profit (derivable: sales - cost)
        raw[i]["profit"] = ""
    by_order = {}                           # missing region on ONE line of multi-line orders
    for i, r in enumerate(raw):
        by_order.setdefault(r["order_id"], []).append(i)
    multi = [ix for ix in by_order.values() if len(ix) > 1]
    rnd.shuffle(multi)
    for ix in multi[:30]:
        raw[ix[0]]["region"] = ""
    raw.extend(dict(raw[rnd.randrange(len(raw))]) for _ in range(35))   # exact duplicate lines
    rnd.shuffle(raw)
    return raw


def main():
    clean = generate_clean_rows()
    raw = make_dirty(clean)
    out = BASE / "data" / "raw" / "retail_orders_raw.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(raw)
    print(f"Wrote {len(raw)} raw rows -> {out.relative_to(BASE)} (clean source rows: {len(clean)})")


if __name__ == "__main__":
    main()
