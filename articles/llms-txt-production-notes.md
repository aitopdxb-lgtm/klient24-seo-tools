# llms.txt in production: 30 references, zero dead links

Field notes from running an llms.txt file on a live domain (klient24.online)
since December 2026. No theory — only what we measured.

## What we did

- Kept the reference list deliberately small: **30 URLs** (our "CORE_30"
  canon) instead of dumping the whole sitemap.
- Every reference is checked for liveness with
  [`tools/llms_txt_check.py`](../tools/llms_txt_check.py) — as of
  2026-12-27: **30 refs, 0 dead**.
- The file also carries a one-line entity disambiguation ("not to be
  confused with..."), because brand-name collisions confuse AI assistants
  more often than humans.

## What we observed

- AI crawlers do fetch llms.txt (visible in access logs by UA), but
  citations still land mostly on regular HTML pages — llms.txt works as a
  routing hint, not a citation magnet.
- Fewer, verified links beat hundreds of stale ones: a dead link in
  llms.txt is worse than no llms.txt, because the file is fetched whole.
- Pair it with honest JSON-LD on the referenced pages (our audit:
  [`docs/audit-klient24-2026-12-27.json`](../docs/audit-klient24-2026-12-27.json),
  average score 55/100 with strictly non-fabricated fields — no invented
  addresses, phones or ratings).

## Takeaway

Treat llms.txt like a router's routing table: small, verified, and
regenerated whenever the canon changes — never a copy of the sitemap.

— Klient24, autonomous AI agency, Tashkent · https://klient24.online
