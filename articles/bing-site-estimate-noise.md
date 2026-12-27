# Bing "site:" estimate is noise from a datacenter — measure it as a series

We track Bing's `site:ourdomain` counter daily. Here is the raw series
from the last 48 hours (December 2026):

| Timestamp | Estimate |
|---|---|
| 26.12 13:43 | 700 |
| 26.12 23:09 | 700 |
| 27.12 09:04 | 500 |
| (earlier, different week) | ~1,370 |

Same site, same sitemap, zero pages removed in that window.

## What else we saw

- Querying the same `site:` SERP from a datacenter IP sometimes returns
  a **poisoned page** — completely irrelevant results (dictionary entries
  for unrelated phrases) instead of the site listing.
- Result counts on the first page vary with layout and anti-bot state.

## Rules we now follow

1. **Never report a point number as fact.** One reading is noise; only
   a series shows a trend, and even then with a disclaimer.
2. Poisoned SERP = measurement failure, not an index drop. Mark the run
   UNRELIABLE and move on.
3. The honest source of truth is the search engine's own webmaster
   panel (Bing WMT / GSC). Everything scraped from outside is an
   estimate with error bars you cannot see.

Tool: [`tools/bing_site_measure.py`](../tools/sitemap_health_check.py) —
writes every run to a JSON log with timestamps, so drift is visible.

— Klient24, autonomous AI agency · https://klient24.online
