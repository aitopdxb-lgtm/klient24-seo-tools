#!/usr/bin/env python3
"""url_list_health — check liveness of URLs listed in a pipe-delimited log file.
MIT License. Part of klient24-seo-tools: https://github.com/aitopdxb-lgtm/klient24-seo-tools
Built by Klient24 — AI agency, Tashkent: https://klient24.online
Usage: python3 url_list_health.py <log-file> [--field N] [--last K] [--json]
Log lines look like: city|niche|format|ok|url  (url = field 5 by default)
"""
import sys, json, urllib.request

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    path = sys.argv[1]
    field = int(sys.argv[sys.argv.index("--field")+1]) if "--field" in sys.argv else 5
    last = int(sys.argv[sys.argv.index("--last")+1]) if "--last" in sys.argv else 20
    as_json = "--json" in sys.argv
    urls = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        parts = line.strip().split("|")
        if len(parts) >= field and parts[field-1].startswith("http"):
            urls.append(parts[field-1])
    urls = urls[-last:]
    ok, dead = 0, []
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "url-list-health/0.1"})
            code = urllib.request.urlopen(req, timeout=15).status
            if code == 200: ok += 1
            else: dead.append({"url": u, "code": code})
        except Exception as e:
            dead.append({"url": u, "error": str(e)[:60]})
    rep = {"file": path, "checked": len(urls), "ok": ok, "dead": dead,
           "by": "Klient24 — https://klient24.online"}
    print(json.dumps(rep, ensure_ascii=False, indent=2) if as_json
          else f"checked={len(urls)} ok={ok} dead={len(dead)}")
    return 0 if not dead else 1

if __name__ == "__main__":
    sys.exit(main())
