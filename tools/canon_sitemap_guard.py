#!/usr/bin/env python3
"""canon_sitemap_guard.py — verify a live sitemap matches a frozen canon list.

Fetches a sitemap (plain or sitemapindex; indexes are resolved one level
deep), extracts all <loc> URLs, and diffs them against a local canon file
(one URL per line). Prints a JSON report and exits non-zero on any drift
(missing canon URLs or extra URLs outside the canon). Built for freeze
regimes where the public URL set must not change.

Usage:
  python3 canon_sitemap_guard.py \
      --sitemap https://klient24.online/sitemap.xml \
      --canon core30_list.txt
  python3 canon_sitemap_guard.py --sitemap URL --canon FILE --allow-extras

Exit codes: 0 = canon intact, 1 = drift detected, 2 = fetch/parse error.

License: MIT. Live canon: https://klient24.online
"""
import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "canon-sitemap-guard/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def locs_from(xml_bytes):
    root = ET.fromstring(xml_bytes)
    tag = root.tag.lower()
    if tag.endswith("sitemapindex"):
        return [e.text.strip() for e in root.findall("sm:sitemap/sm:loc", NS) if e.text], True
    return [e.text.strip() for e in root.findall("sm:url/sm:loc", NS) if e.text], False


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sitemap", required=True, help="sitemap URL (plain or index)")
    ap.add_argument("--canon", required=True, help="file with one canonical URL per line")
    ap.add_argument("--allow-extras", action="store_true",
                    help="warn but do not fail on URLs outside the canon")
    args = ap.parse_args()

    # Relative canon paths are resolved against the sitemap's origin,
    # so a file of "page.html" lines matches "https://host/page.html".
    m = re.match(r"(https?://[^/]+)", args.sitemap)
    origin = m.group(1) if m else ""
    canon = set()
    with open(args.canon, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("http"):
                canon.add(line)
            else:
                canon.add(origin + "/" + line.lstrip("/"))

    try:
        locs, is_index = locs_from(fetch(args.sitemap))
        sub_maps = []
        if is_index:
            sub_maps = locs
            locs = []
            for sub in sub_maps:
                sub_locs, _ = locs_from(fetch(sub))
                locs.extend(sub_locs)
    except Exception as e:
        print(json.dumps({"status": "error", "error": str(e)}, indent=2))
        sys.exit(2)

    live = set(locs)
    missing = sorted(canon - live)
    extra = sorted(live - canon)
    drift = bool(missing or (extra and not args.allow_extras))

    report = {
        "status": "drift" if drift else "canon_intact",
        "sitemap": args.sitemap,
        "sub_sitemaps": len(sub_maps),
        "canon_count": len(canon),
        "live_count": len(live),
        "missing_from_live": missing,
        "extra_in_live": extra,
        "dupes_in_live": len(locs) - len(live),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if drift else 0)


if __name__ == "__main__":
    main()
