# Methodology

## Collection
- A fixed basket (basket.csv) of products across 8 categories, 2-3 brands
  per item where possible, from the public product pages of Migros, A101
  and CarrefourSA online stores.
- One collection run per day, slow request rate (4-8 seconds between
  pages), honest user agent. Only listed shelf prices are recorded; no
  accounts, no personal data, nothing behind a login.
- Each observation: date, retailer, product, price in TRY, success flag.

## Index
- Elementary level: within each category, the daily price relatives
  p_t / p_{t-1} are combined with an unweighted geometric mean (Jevons),
  the standard for elementary aggregates without quantity data.
- Aggregation: category indices are combined with fixed weights inspired
  by the structure of the official CPI basket, renormalized to the
  categories covered here (see WEIGHTS in scripts/index.py).
- Chaining: the headline index is chained daily from a base of 100.

## Data rules
- Missing observation: last observed price carried forward up to 7 days.
- A product missing more than 7 days is dropped from relatives until it
  reappears; permanent disappearances are replaced by the closest
  substitute and the substitution is recorded in LOG.md.
- Obvious scrape errors (price change of more than +/-50% in one day that
  reverses the next day) are flagged and reviewed by hand before use.

## Comparison to official statistics
- Monthly: compare the index's calendar-month change with TUIK CPI
  (headline and food subindex) and with ENAG, once at least one full
  calendar month of data exists.
- This index measures online listed prices of a small fixed basket in
  one city's delivery area. It is not a replacement for CPI; divergences
  are findings to explain, not accusations.

## Reference
Cavallo, A. and Rigobon, R. (2016), "The Billion Prices Project: Using
Online Prices for Measurement and Research", Journal of Economic
Perspectives 30(2).
