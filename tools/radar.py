#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Klient24 radar: 2GIS/OSM vertical scrape (Tashkent) + SERP probes.
Runs in GitHub Actions (full internet). Commits results to data/ and serp/.
ZERO FABRICATION: only real fetched data; failures logged, not hidden."""
import json, os, time, urllib.request, urllib.parse, csv, datetime, re

UA = {"User-Agent": "klient24-radar/0.1 (research; https://klient24.online)"}
BBOX = "41.15,69.05,41.45,69.45"  # Tashkent
OUT = os.path.dirname(os.path.abspath(__file__)) + "/.."
TODAY = datetime.date.today().isoisoformat() if hasattr(datetime.date, 'isoisoformat') else datetime.date.today().isoformat()

OVERPASS_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

VERTICALS = {
    "barbershops": 'node["shop"="hairdresser"](B);node["name"~"barber|барбер|Барбер"](B);',
    "clinics": 'node["amenity"~"clinic|doctors|dentist"](B);node["healthcare"~"clinic|dentist|laboratory"](B);',
    "hotels": 'node["tourism"~"hotel|hostel|guest_house"](B);',
    "cafes_restaurants": 'node["amenity"~"cafe|restaurant|fast_food"](B);',
}

def fetch(url, data=None):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")

def scrape_vertical(name, body_q):
    q = ('[out:json][timeout:120];(' + body_q.replace("B", BBOX) + ');out tags center;')
    raw = None
    last_err = None
    for mirror in OVERPASS_MIRRORS:
        for attempt in range(2):
            try:
                raw = fetch(mirror, data=("data=" + urllib.parse.quote(q)).encode())
                break
            except Exception as e:
                last_err = e
                time.sleep(5)
        if raw is not None:
            break
    if raw is None:
        raise last_err
    els = json.loads(raw).get("elements", [])
    rows = []
    seen = set()
    for e in els:
        t = e.get("tags", {})
        nm = t.get("name", "").strip()
        if not nm or nm in seen:
            continue
        seen.add(nm)
        rows.append({
            "name": nm,
            "phone": t.get("phone", t.get("contact:phone", "")),
            "website": t.get("website", t.get("contact:website", "")),
            "hours": t.get("opening_hours", ""),
            "instagram": t.get("contact:instagram", ""),
            "lat": e.get("lat", ""), "lon": e.get("lon", ""),
        })
    return rows

def main():
    log = {"date": TODAY, "verticals": {}, "serp": {}, "errors": []}
    os.makedirs(OUT + "/data", exist_ok=True)
    os.makedirs(OUT + "/serp", exist_ok=True)
    # --- 1. скрап вертикалей ---
    for name, q in VERTICALS.items():
        try:
            rows = scrape_vertical(name, q)
            with open(f"{OUT}/data/{name}-tashkent.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["name","phone","website","hours","instagram","lat","lon"])
                w.writeheader(); w.writerows(rows)
            n = len(rows)
            log["verticals"][name] = {
                "n": n,
                "phone_pct": round(sum(1 for r in rows if r["phone"]) / n * 100) if n else 0,
                "website_pct": round(sum(1 for r in rows if r["website"]) / n * 100) if n else 0,
                "hours_pct": round(sum(1 for r in rows if r["hours"]) / n * 100) if n else 0,
                "instagram_pct": round(sum(1 for r in rows if r["instagram"]) / n * 100) if n else 0,
            }
        except Exception as ex:
            log["errors"].append(f"scrape {name}: {ex}")
        time.sleep(5)
    # --- 2. SERP-пробники (Bing + DDG lite) ---
    queries = ["Клиент24 Ташкент", "klient24.online", "продвижение кафе Ташкент 2ГИС",
               "продвижение стоматологии Ташкент", "вывод на карты Ташкент цена",
               "GEO продвижение Узбекистан", "кафе у метро Ташкент"]
    for q in queries:
        hit = {"bing": None, "ddg": None}
        try:
            h = fetch("https://www.bing.com/search?q=" + urllib.parse.quote(q) + "&count=30")
            hit["bing"] = h.count("klient24.online")
        except Exception as ex:
            log["errors"].append(f"bing {q}: {ex}")
        time.sleep(3)
        try:
            h = fetch("https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(q))
            hit["ddg"] = h.count("klient24.online")
        except Exception as ex:
            log["errors"].append(f"ddg {q}: {ex}")
        log["serp"][q] = hit
        time.sleep(3)
    with open(f"{OUT}/serp/{TODAY}.json", "w") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    print(json.dumps(log, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
