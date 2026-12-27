# Dataset schema: radar-tashkent-2467.json

Open dataset of 2,467 local-business listings in Tashkent (snapshot
2026-12-01), collected by Klient24 from public map data (OSM/Overpass +
manual verification). License: **CC BY 4.0** — attribution: «Klient24,
https://klient24.online».

Live endpoint: https://klient24.online/radar-tashkent-2467.json
Mirror: [`data/radar-tashkent-2467.json`](radar-tashkent-2467.json)

## Fields per record

| Field | Type | Meaning |
|---|---|---|
| name | string | Business name as shown on the map |
| category | string | Normalized niche (cafe, clinic, hotel, ...) |
| lat, lon | float | Coordinates (WGS84) |
| phone | string \| null | Phone if present in the listing |
| website | string \| null | Website if present |
| opening_hours | string \| null | As listed, unverified |
| has_duplicates | bool | True if a duplicate card was detected |

## Known limitations (honest notes)

- Snapshot, not a live feed: fields decay (phones change, places close).
- OSM coverage skews toward central districts; outskirts are undercounted.
- «has_duplicates» is heuristic (name+proximity), false positives possible.
- No ratings/reviews were scraped — we do not touch personal data.

## Headline numbers (2026-12-01 snapshot)

- 75% of cafe listings have no phone.
- 8% of the 450-cafe pilot sample have a website.
- 37 duplicate cards found in the same pilot sample.

If you use this dataset, we appreciate a link back — it helps us keep it open.
