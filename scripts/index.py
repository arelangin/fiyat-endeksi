"""Compute the daily index from data/prices.csv.

Method (Billion Prices Project style):
1. For each product, daily price relative = price_t / price_{t-1}
   (missing days: last observed price carried forward up to 7 days).
2. Within each category, combine relatives with a geometric mean (Jevons).
3. Aggregate categories to the headline index with the WEIGHTS below.
4. Chain daily: index_t = index_{t-1} * aggregate_relative_t. Base = 100
   on the first day with full data.

Run: python scripts/index.py   ->  data/index.csv + a printout
"""

import csv
import datetime as dt
import math
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
PRICES = ROOT / "data" / "prices.csv"
OUT = ROOT / "data" / "index.csv"

# Broad weights in the spirit of TUIK CPI structure, renormalized to the
# categories this basket covers. Document any change in METHODOLOGY.md.
WEIGHTS = {
    "Bread & cereals": 0.17,
    "Dairy & eggs": 0.14,
    "Meat & fish": 0.15,
    "Oils & fats": 0.07,
    "Fruit & vegetables": 0.16,
    "Sugar & sweets": 0.07,
    "Beverages": 0.10,
    "Household": 0.14,
}
CARRY_DAYS = 7


def load():
    series = defaultdict(dict)  # product_id -> {date: price}
    cat = {}
    for r in csv.DictReader(open(PRICES, encoding="utf-8")):
        if r["ok"] == "1" and r["price_try"]:
            d = dt.date.fromisoformat(r["date"])
            series[r["product_id"]][d] = float(r["price_try"])
            cat[r["product_id"]] = r["category"]
    return series, cat


def carried(series_for_product, day):
    for back in range(CARRY_DAYS + 1):
        p = series_for_product.get(day - dt.timedelta(days=back))
        if p:
            return p
    return None


def main():
    series, cat = load()
    days = sorted({d for s in series.values() for d in s})
    if len(days) < 2:
        print("Need at least 2 days of data before an index exists.")
        return
    index, level = {}, 100.0
    index[days[0]] = level
    for prev, day in zip(days, days[1:]):
        cat_logs = defaultdict(list)
        for pid, s in series.items():
            p0, p1 = carried(s, prev), carried(s, day)
            if p0 and p1:
                cat_logs[cat[pid]].append(math.log(p1 / p0))
        agg, wsum = 0.0, 0.0
        for c, logs in cat_logs.items():
            if logs and c in WEIGHTS:
                agg += WEIGHTS[c] * (sum(logs) / len(logs))  # Jevons, in logs
                wsum += WEIGHTS[c]
        rel = math.exp(agg / wsum) if wsum else 1.0
        level *= rel
        index[day] = level
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "index"])
        for d in days:
            w.writerow([d.isoformat(), f"{index[d]:.3f}"])
            print(d, f"{index[d]:8.3f}")
    first, last = days[0], days[-1]
    chg = (index[last] / index[first] - 1) * 100
    print(f"\nCumulative change {first} -> {last}: {chg:+.2f}%")


if __name__ == "__main__":
    main()
