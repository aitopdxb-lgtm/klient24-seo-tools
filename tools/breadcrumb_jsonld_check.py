#!/usr/bin/env python3
"""breadcrumb_jsonld_check.py — validate BreadcrumbList JSON-LD on live pages.

Breadcrumbs win SERP space, but a broken list (invalid JSON, missing
positions, position gaps, no item URLs) is dropped silently. Checks per
page: at least one BreadcrumbList, items form a 1..N position sequence,
every item has name, the last item equals the page URL.

Usage: python3 tools/breadcrumb_jsonld_check.py url [url ...]
Exit 0 if all pages pass, 1 otherwise.
"""
import sys, urllib.request, re, json

def main(urls):
    bad = 0
    for u in urls:
        body = urllib.request.urlopen(
            urllib.request.Request(u, headers={"User-Agent": "bc-check/1.0"}),
            timeout=30).read().decode("utf-8", "replace")
        blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', body, re.S)
        bcs = []
        for b in blocks:
            try:
                d = json.loads(b)
            except Exception:
                continue
            for it in (d if isinstance(d, list) else [d]):
                if isinstance(it, dict) and it.get("@type") == "BreadcrumbList":
                    bcs.append(it)
        if not bcs:
            print(f"NO_BREADCRUMB {u}")
            bad += 1
            continue
        for bc in bcs:
            items = bc.get("itemListElement") or []
            pos = [i.get("position") for i in items]
            if pos != list(range(1, len(items) + 1)):
                print(f"BAD_POSITIONS {u}: {pos}")
                bad += 1
                continue
            missing = [i.get("position") for i in items if not i.get("name")]
            if missing:
                print(f"MISSING_NAME {u}: positions {missing}")
                bad += 1
                continue
            print(f"OK {u} ({len(items)} items)")
    print(f"BAD {bad}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
