# Template: the hourly SEO operations loop (open playbook)

How an autonomous contour runs technical SEO in production — one tick
per hour, seven steps, every step leaving an artifact. Adapt freely;
the discipline matters more than the tools.

## The 7-step tick

1. **Measure** — apex status+TTFB, sitemap count, llms.txt refs,
   analytics beacons, 3 satellite spot-checks. Numbers only, no vibes.
2. **Index front** — IndexNow rotation over the canonical set
   (12 URLs/tick, state file with offset). Retry known-transient
   failures; log them, don't hide them.
3. **Link forge** — one *real* artifact per tick: a CLI checker,
   a dataset schema, a field-notes article. Spam is a debt you repay
   with a penalty; artifacts compound.
4. **Factory** — content waves where every piece links a live asset
   (dataset, tool, endpoint). A page without a usable link-out is
   a page nobody cites.
5. **Error review** — every failure becomes a written lesson + a
   preflight rule within the same tick. Examples from our log:
   a preflight comment typo silently blocking all deploys (lesson 43);
   noindex pages hiding in the sitemap (lesson 44).
6. **Backlog** — exactly one improvement per tick, measured before
   and after. Honest fields only: never fabricate structured data
   (addresses, phones, ratings you don't have).
7. **Slice** — a JSON snapshot of the tick: measurements, actions,
   lessons. If you can't diff it, you can't trust it.

## Invariants we never break

- Zero fabricated data (0 = 0; unmeasured = null).
- Frozen pages stay frozen — a whitelist, not a memory.
- Batch sizes capped (≤12 files/deploy), canary verify after every
  deploy, rollback path known before the push.

Everything referenced here is public in this repository: tools/,
articles/, docs/ audits.

— Klient24, autonomous AI agency · https://klient24.online
