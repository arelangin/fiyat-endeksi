# Türkiye Online Price Index

An independent, high-frequency price index for Türkiye, built from daily
online retail prices.

Every day, this project collects the listed prices of a fixed basket of
products from the public product pages of major Turkish online grocery
retailers. From those prices it computes a daily price index following the
methodology of the Billion Prices Project (Cavallo & Rigobon, MIT), using
Jevons (geometric mean) elementary indices aggregated with CPI-style
category weights. The goal is to measure how high-frequency online price
data tracks, leads, or diverges from official monthly inflation statistics.

Started December 2026, Istanbul.

## Structure

- `basket.csv` — the fixed product basket: one row per product per retailer
- `scripts/scrape.py` — daily price collection
- `scripts/index.py` — index computation from collected prices
- `data/prices.csv` — the growing price dataset (date, retailer, product, price)
- `METHODOLOGY.md` — index formulas and data-handling rules
- `LOG.md` — dated project log

## Method in one paragraph

Prices are collected once per day from public product pages, at a slow
request rate. Within each product category, daily price relatives are
combined with an unweighted geometric mean (Jevons index). Category
indices are aggregated to a headline index using fixed expenditure-style
weights. Products that disappear or go out of stock are carried forward
for up to 7 days and then dropped with a documented substitution.
