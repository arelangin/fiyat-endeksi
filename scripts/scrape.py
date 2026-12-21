"""Daily price collection for the Türkiye Online Price Index.

Reads basket.csv, visits each product URL with a real (headless) browser,
extracts the price, and appends rows to data/prices.csv.

Run manually:  python scripts/scrape.py
Run daily:     the included GitHub Actions workflow, or cron/launchd.

Requires: pip install playwright && playwright install chromium
"""

import csv
import datetime
import pathlib
import random
import re
import sys
import time

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASKET = ROOT / "basket.csv"
OUT = ROOT / "data" / "prices.csv"

# Default price selectors tried per retailer, in order. If none works for a
# product, put a product-specific selector in the css_selector column of
# basket.csv (find it with right-click > Inspect on the price in Chrome).
DEFAULT_SELECTORS = {
    "migros": ["[class*='price']", "[data-testid*='price']"],
    "a101": ["[class*='price']"],
    "carrefoursa": ["[class*='price']", ".item-price"],
}

PRICE_RE = re.compile(r"(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})|\d+(?:,\d{1,2})?)\s*(?:TL|₺)?")


def parse_price(text: str):
    """Pull a Turkish-formatted price (1.234,56) out of element text."""
    m = PRICE_RE.search(text.replace("\u00a0", " "))
    if not m:
        return None
    return float(m.group(1).replace(".", "").replace(",", "."))


def main():
    rows = list(csv.DictReader(open(BASKET, encoding="utf-8")))
    todo = [r for r in rows if r["url"].strip()]
    if not todo:
        sys.exit("basket.csv has no URLs yet - paste product URLs first.")

    today = datetime.date.today().isoformat()
    OUT.parent.mkdir(exist_ok=True)
    new_file = not OUT.exists()
    out = open(OUT, "a", newline="", encoding="utf-8")
    w = csv.writer(out)
    if new_file:
        w.writerow(["date", "retailer", "product_id", "category",
                    "product_name", "price_try", "ok", "note"])

    ok_count = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            user_agent="Mozilla/5.0 (research; daily price index; contact in repo)")
        for r in todo:
            price, note = None, ""
            selectors = ([r["css_selector"]] if r["css_selector"].strip()
                         else DEFAULT_SELECTORS.get(r["retailer"], ["[class*='price']"]))
            try:
                page.goto(r["url"], timeout=45000, wait_until="domcontentloaded")
                page.wait_for_timeout(3500)  # let JS render prices
                for sel in selectors:
                    for el in page.locator(sel).all()[:6]:
                        price = parse_price(el.inner_text())
                        if price:
                            break
                    if price:
                        break
                if price is None:
                    note = "price not found"
            except Exception as e:
                note = f"error: {type(e).__name__}"
            w.writerow([today, r["retailer"], r["product_id"], r["category"],
                        r["product_name"], price if price else "", 1 if price else 0, note])
            ok_count += bool(price)
            print(f"{r['product_id']:22s} {price if price else 'FAIL  ' + note}")
            time.sleep(random.uniform(4, 8))  # be polite: slow crawl
        browser.close()
    out.close()
    print(f"\n{today}: {ok_count}/{len(todo)} prices collected -> {OUT}")


if __name__ == "__main__":
    main()
