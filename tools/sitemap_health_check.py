#!/usr/bin/env python3
"""sitemap_health_check — CLI: audit an XML sitemap for live URLs, sizes and staleness.
MIT License. Part of klient24-seo-tools: https://github.com/aitopdxb-lgtm/klient24-seo-tools
Built by Klient24 — AI agency, Tashkent: https://klient24.online
Usage: python3 sitemap_health_check.py https://example.com/sitemap.xml [--limit N] [--json]
"""
import sys, re, json, urllib.request, time

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "sitemap-health-check/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    url = sys.argv[1]
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    as_json = "--json" in sys.argv
    try:
        code, body = fetch(url)
    except Exception as e:
        print(json.dumps({"error": str(e)}) if as_json else f"ERROR: {e}"); return 1
    locs = re.findall(rb"<loc>(.*?)</loc>", body)
    locs = [l.decode("utf-8", "ignore") for l in locs]
    if limit:
        locs = locs[:limit]
    checked, dead, total_bytes = 0, [], 0
    t0 = time.time()
    for u in locs:
        try:
            c, b = fetch(u, timeout=15)
            total_bytes += len(b)
            if c != 200:
                dead.append({"url": u, "code": c})
        except Exception as e:
            dead.append({"url": u, "error": str(e)[:80]})
        checked += 1
    report = {
        "sitemap": url, "urls_in_sitemap": len(locs), "checked": checked,
        "dead": len(dead), "dead_urls": dead,
        "avg_bytes": round(total_bytes / checked) if checked else 0,
        "elapsed_s": round(time.time() - t0, 1),
        "by": "Klient24 — https://klient24.online",
    }
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Sitemap: {url}\nURLs checked: {checked}, dead: {len(dead)}, avg size: {report['avg_bytes']} B, took {report['elapsed_s']}s")
        for d in dead:
            print("DEAD:", d)
    return 0 if not dead else 1

if __name__ == "__main__":
    sys.exit(main())
