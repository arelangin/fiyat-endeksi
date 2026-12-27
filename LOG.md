# Project log

## 2026-12-21
Project started. Repo created, basket drafted (8 categories, ~60 product
slots across Migros, A101, CarrefourSA), scraper and index scripts written,
methodology documented. Next: fill product URLs, first manual collection run.

## 2026-12-21 (evening)
- Filled product URLs for 52 of 60 basket items (35 Migros, 17 A101). Picked mainstream brands and store brands in the stated sizes; a few sizes changed to what the store actually sells (yoğurt 1.5kg, reçel 1800g, sıvı sabun 3L, A101 eggs M instead of L).
- CarrefourSA site was down for maintenance, so its 8 rows are still empty.

## 2026-12-27
- Checked the first 6 days of automatic collection (22 to 27 Dec). The runs all completed, but the data was not usable: on Migros the old parser read the package size as the price (e.g. 1.0 for 1 kg çay), and on A101 no prices were found at all.
- Rewrote price extraction: Migros now reads the price from the site's own product search data, matched to the exact product; other sites use structured data or the first ₺/TL price next to the product title. Prices without a currency mark are no longer accepted, and a bot-check page is recorded as blocked.
- Moved the old file to data/prices_v1_broken.csv. Clean collection restarts from the next run.
- First run with the new scraper: Migros 32/35 correct; A101 blocked by its bot check on GitHub's US servers (as expected). Added a second Migros lookup by product name for the 3 misses.
- Decision: A101 dropped for now because its bot protection blocks the GitHub servers. Its 17 basket items were replaced with the closest Migros products (same item, similar size). The index is Migros-only until a second retailer that allows automated collection is added (CarrefourSA to be retested when its site is back).
