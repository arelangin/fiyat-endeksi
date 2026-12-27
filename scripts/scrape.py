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

# Price must carry a currency mark, so package sizes ("400 G", "1 L") are never
# mistaken for prices.
TL_RE = re.compile(r"(?:₺\s*([\d.]+(?:,\d{1,2})?))|(?:([\d.]+(?:,\d{1,2})?)\s*(?:TL|₺))")


def tr_number(s: str):
    """Turkish format 1.234,56 -> 1234.56"""
    try:
        return float(s.replace(".", "").replace(",", "."))
    except ValueError:
        return None


def migros_price(page, url, name=""):
    """Migros: ask the site's own search endpoint (the same one its pages use)
    and pick the exact product by its URL slug. Returns TRY."""
    slug = url.rstrip("/").split("/")[-1]
    words = re.sub(r"-p-[0-9a-f]+$", "", slug).replace("-", " ")
    # try the slug words first, then the basket's product name (Turkish letters)
    for q in [words, name]:
        if not q:
            continue
        data = page.evaluate(
            """async (q) => {
                const r = await fetch('/rest/search/screens/products?q=' + encodeURIComponent(q));
                return await r.json();
            }""", q)
        for item in (data.get("data", {}).get("searchInfo", {}).get("storeProductInfos") or []):
            if item.get("prettyName") == slug:
                if item.get("status") != "IN_SALE":
                    return None, "not in sale"
                return item["shownPrice"] / 100, ""
        page.wait_for_timeout(1000)
    return None, "slug not in search results"


def page_price(page):
    """Generic: structured data first, then the first ₺/TL price near the title."""
    # 1) schema.org JSON-LD
    for raw in page.locator("script[type='application/ld+json']").all_inner_texts():
        m = re.search(r'"price"\s*:\s*"?([\d.,]+)', raw)
        if m:
            g = m.group(1)
            v = tr_number(g) if ("," in g and "." in g) else float(g.replace(",", "."))
            if v:
                return v, "jsonld"
    # 2) meta tags
    for sel in ["meta[itemprop='price']", "meta[property='product:price:amount']"]:
        if page.locator(sel).count():
            v = page.locator(sel).first.get_attribute("content")
            if v:
                return float(v.replace(",", ".")), "meta"
    # 3) text: first currency-marked number in the block that holds the h1
    text = page.evaluate("""() => {
        const h = document.querySelector('h1');
        let el = h;
        for (let i = 0; el && i < 6; i++) {
            el = el.parentElement;
            if (el && /₺|TL/.test(el.innerText)) return el.innerText;
        }
        return '';
    }""")
    m = TL_RE.search(text.replace("\u00a0", " "))
    if m:
        return tr_number(m.group(1) or m.group(2)), "text"
    return None, "price not found"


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
    migros_home = False
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 (research: github.com/arelangin/fiyat-endeksi)")
        for r in todo:
            price, note = None, ""
            try:
                if r["retailer"] == "migros":
                    if migros_home is False:
                        page.goto("https://www.migros.com.tr/", timeout=45000,
                                  wait_until="domcontentloaded")
                        page.wait_for_timeout(3000)
                        migros_home = True
                    price, note = migros_price(page, r["url"], r["product_name"])
                else:
                    migros_home = False
                    page.goto(r["url"], timeout=45000, wait_until="domcontentloaded")
                    page.wait_for_timeout(4000)  # let JS render prices
                    title = page.title()
                    if "moment" in title.lower() or "attention" in title.lower():
                        note = "blocked (bot check)"
                    else:
                        price, note = page_price(page)
                        if price is not None and not (0.5 <= price <= 50000):
                            price, note = None, f"implausible {price}"
                        elif price is not None:
                            note = ""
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
